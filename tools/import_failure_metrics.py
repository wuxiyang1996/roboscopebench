"""Extract the program counts and physical measurements in talk slides 15–18.

Run offline with the December 21 archive as the only argument. Read verified CSV
and JSON members directly. Only the measurements selected below go to the site.
"""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import re
from statistics import mean
from zipfile import ZipFile

from benchmark_data import MODELS, load_results

CONTENT = Path(__file__).resolve().parents[1] / 'site/content'
ROOT = 'RoboScopeBench-20261221/'
AUDIT = 'evidence/audit-20261216/Evidence/'
INDEX_HASH = '008633aab0ea4b840a24563634659a4b32e8810f76eb1845f4d50fe74e0c835a'
REPLAY_HASH = '83518c8294c356dd6e132baf3bd9cbd8af3328de8e120ec6ad5a340e5916ad17'
HOLD_HASH = 'da51ab5ed87c01cf2b32a690be7bc69d982a206183b2d7d234d6e05aa0ee82cd'
ALIASES = {'GPT-6.3-Astra': 'Astra 6.3', 'Astra': 'Astra 6'}
FIXED = ('Astra 6.3', 'Fable 5.2', 'Astra 6')


def verified(archive, member, digest):
    blob = archive.read(ROOT + member)
    if hashlib.sha256(blob).hexdigest() != digest:
        raise ValueError('Unexpected archive member. Check the December 21 snapshot.')
    return blob


def program_outcome(exit_info, score, passed):
    code = exit_info['exit_code']
    if code not in (0, 1, 137) or (code == 137) != exit_info['timed_out']:
        raise ValueError('Unrecognized program termination')
    if code:
        if passed or score:
            raise ValueError('Nonzero exit with credit')
        return 'timeout' if code == 137 else 'error'
    if passed:
        return 'pass'
    return 'partial' if score > 0 else 'normal_zero'


def rally(episode):
    # The landing is measured even when a speed violation invalidates the rally.
    shots = episode['physical']['shots']
    returns = [s for s in shots if s['side'] == -1 and s['legal']]
    return {
        'hits': sum(s['target_hit'] is True for s in returns),
        'error_cm': round(100 * mean(s['target_error'] for s in returns), 2) if returns else None,
    }


def flasks(episode):
    physical = episode['physical']
    damage = physical['damage']
    delivered = physical['evaluator_last']['delivered']
    if damage['rule'] != 'ft_v02' or len(delivered) != 3 or delivered.keys() != damage['broken'].keys():
        raise ValueError('Unexpected flask evaluation')
    row = {'placed': sum(delivered.values()), 'intact': sum(not v for v in damage['broken'].values())}
    if episode['success']:
        row['success_s'] = round(physical['success_time_s'], 2)
    elif row['placed'] == 3 and row['intact'] < 3:
        row['break_s'] = round(min(t for t in damage['first_break_time_s'].values() if t is not None), 2)
    return row


def shelf(episode):
    outcome = episode['native_outcome']
    if outcome['detail']['hold_window_s'] != 3:
        raise ValueError('Unexpected exit window')
    # The evaluator reports a count only when the robot left the zone.
    inside = 'all'
    for reason in outcome['reasons']:
        if 'not entirely in Q' in reason:
            inside = int(re.search(r'\((\d+)/151\)', reason).group(1))
    return {'peak_mps': outcome['detail']['max_base_speed_hold'], 'inside': inside}


def extract(archive):
    scores = load_results(CONTENT)
    handlers = {'TT-R-U-G': rally, 'FT-L1.F': flasks, 'H1S-09': shelf}
    cases = {cid: {} for cid in handlers}
    outcomes = {model: {} for model in FIXED}
    index = verified(archive, 'case-evidence-index.csv', INDEX_HASH)
    for entry in csv.DictReader(io.StringIO(index.decode('utf-8-sig'))):
        model = ALIASES.get(entry['model'], entry['model'])
        cid = entry['case']
        if model not in MODELS or (model not in FIXED and cid not in cases):
            continue
        verdict = json.loads(verified(archive, entry['verdict'], entry['verdict_sha256']))
        score, passed = scores[cid, model]
        if entry['valid'] != 'True' or (score, passed) != (verdict['score'], verdict['success']):
            raise ValueError(f'Verdict differs from the published score for {cid}, {model}')
        episode = (verdict.get('per_episode') or [{}])[0]
        exit_info = episode.get('agent_exit', {})
        if model in FIXED and exit_info.get('exit_code') is not None:
            outcomes[model][cid] = program_outcome(exit_info, score, passed)
        if cid in cases:
            cases[cid][model] = {**handlers[cid](episode), 'passed': passed}

    # Peak speeds and continuous hold duration come from the archived rechecks.
    for row in json.loads(verified(archive, AUDIT + 'ft.json', REPLAY_HASH)):
        if row['case'] == 'TT-R-U-G':
            replay = row['rally_replay']
            if not replay['source_hash_verified'] or replay['different_fields'] or replay['limit'] != 3.2:
                raise ValueError('Inconsistent rally replay')
            model = ALIASES.get(row['model'], row['model'])
            cases[row['case']][model]['joint_rad_s'] = round(replay['raw_vmax'], 2)
    for row in json.loads(verified(archive, AUDIT + 'h.json', HOLD_HASH)):
        if row['case'] == 'H1S-09' and row['model'] == 'Fable 5.2':
            cases[row['case']][row['model']]['hold_s'] = row['stationary_base_seconds']

    shared = set.intersection(*(set(o) for o in outcomes.values()))
    if len(shared) != 210:
        raise ValueError('Unexpected intersection of recorded program exits')
    fields = ('pass', 'partial', 'normal_zero', 'error', 'timeout')
    programs = []
    for model in FIXED:
        counts = Counter(outcomes[model][cid] for cid in shared)
        programs.append({key: counts[key] for key in fields})
    return {'models': MODELS, 'programs': programs,
            'cases': {cid: [rows[m] for m in MODELS] for cid, rows in cases.items()}}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    with ZipFile(parser.parse_args().archive) as source:
        metrics = extract(source)
    output = CONTENT / 'failure_metrics.json'
    output.write_bytes((json.dumps(metrics, indent=2, allow_nan=False) + '\n').encode('utf-8'))
