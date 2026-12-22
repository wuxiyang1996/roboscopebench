"""Build the six-system RoboScopeBench figures from the site's retained results."""
import csv
from collections import Counter, defaultdict
from statistics import mean


MODELS = ['Astra 6.3', 'Fable 5.2', 'Astra 6', 'Gemini 4 Argon', 'Kimi K3', 'DeepSeek V4 Pro']
TOOL_MAKING = {'MTC-L1', 'MTC-L2'}


def _rows(path):
    with path.open(encoding='utf-8-sig', newline='') as source:
        yield from csv.DictReader(source)


def load_results(content, records=None):
    """Map (case ID, display name) to the native score and independent pass flag."""
    results = {}

    def add(cid, model, score, passed):
        key = cid, model
        if key in results or not 0 <= score <= 1 or passed not in ('True', 'False'):
            raise ValueError(f'Duplicate or invalid benchmark result for {key}')
        results[key] = score, passed == 'True'

    for row in _rows(content / 'model-case-results.csv'):
        model = 'Astra 6' if row['model'] == 'Astra' else row['model']
        if model not in MODELS[1:]:
            continue
        cid = row['case']
        if row['status'] != 'valid' or (records is not None and records[cid]['family'] != row['family']):
            raise ValueError(f'Expected a valid benchmark result for {cid}, {model}')
        add(cid, model, float(row['native_score']), row['native_success'])

    # Keep the historical leaderboard intact. H1S-01 passed with a score of 0.35.
    for row in _rows(content / 'astra63-results.csv'):
        add(row['case'], 'Astra 6.3', float(row['score']), row['pass'])
    return results


def _cases(site):
    content = site.SOURCE / 'content'
    results = load_results(content, site.RECORDS)

    # The atlas roster preserves repeated platforms (e.g. two G1s). CSV row
    # order follows source/family-order.csv in the curated Figure A.1 package.
    rows = list(_rows(content / 'benchmark-rosters.csv'))
    ids = {r['case'] for r in rows}
    if (len(rows) != len(ids) or ids != site.RECORDS.keys()
            or results.keys() != {(cid, model) for cid in ids for model in MODELS}):
        raise ValueError('Benchmark rosters, task gallery and six-system results must cover the same IDs')
    # Check the source tags without adding another field to the public case schema.
    _check('tool-making tags', {cid for cid in ids if 'tool-making' in site.FACETS['records'][cid]['task']},
           TOOL_MAKING)

    cases = []
    for row in rows:
        cid = row['case']
        family = site.RECORDS[cid]['family']
        facets = site.FACETS['records'][cid]
        tags = facets['task']
        levels = sorted(level.upper() for level in facets['difficulty'])
        scores, passed = zip(*(results[cid, model] for model in MODELS))
        cases.append({
            'id': cid, 'family': family, 'category': site.BY_CATEGORY[family]['id'],
            'roster': row['roster'], 'team': 'collaboration' in tags,
            'level': max(levels), 'levels': levels, 'exit': 'safe-exit' in tags,
            'toolSelection': 'tool-selection' in tags, 'tools': facets['tools'],
            'scores': list(scores), 'passed': list(passed), 'matches': [],
        })
    return cases


def _match_key(case):
    return case['family'], case['roster'], frozenset(case['tools']) - {'none'}


def _joint_passes(case, goals):
    return [case['passed'][i] and any(g['passed'][i] for g in goals) for i in range(3)]


def _criteria(cases):
    """Populate matched IDs and compute the three independent overlap rows."""
    by_family = defaultdict(list)
    by_key = defaultdict(list)
    tools, rosters, exits = [], [], []
    for goal in cases:
        if goal['exit']:
            continue
        by_family[goal['family']].append(goal)
        by_key[_match_key(goal)].append(goal)
        if goal['toolSelection']:
            tools.append({'id': goal['id'], 'passed': goal['passed'][:3]})

    for family, goals in by_family.items():
        if len({g['roster'] for g in goals}) >= 2:
            covered = [len({g['roster'] for g in goals if g['passed'][i]}) >= 2 for i in range(3)]
            rosters.append({'id': family, 'passed': covered})

    for case in cases:
        if not case['exit']:
            continue
        goals = by_key.get(_match_key(case))
        if goals:
            case['matches'] = sorted(g['id'] for g in goals)
            exits.append({'id': case['id'], 'passed': _joint_passes(case, goals)})

    # Keep each pass combination together, with IDs breaking ties.
    return [sorted(group, key=lambda x: (tuple(not p for p in x['passed']), x['id']))
            for group in (tools, rosters, exits)]


def _check(label, actual, expected):
    if actual != expected:
        raise ValueError(f'RoboScopeBench {label} differs from the paper: {actual} != {expected}')


def _team_size(roster):
    # A repeated platform can also occur in a mixed team, e.g. G1 + 2 × Go2.
    return sum(int(part.split(' × ')[0]) if ' × ' in part else 1 for part in roster.split(' + '))


def _coverage(goals, controlled):
    rosters = defaultdict(set)
    for goal in goals:
        family, roster, tools = _match_key(goal)
        key = (family, _team_size(roster), tools) if controlled else (family,)
        rosters[key].add(roster)
    # A family may qualify under several team sizes or tool sets. Count it once.
    return len({key[0] for key, teams in rosters.items() if len(teams) >= 2})


def discussion_data(cases):
    """Compute discussion figures from the matched cases returned by benchmark_data.

    Coverage and exit rows contain counts in MODELS[:3] order followed by the denominator.
    """
    by_id = {c['id']: c for c in cases}
    histogram = Counter(sum(c['passed']) for c in cases)
    _check('pass multiplicity', histogram, {0: 124, 1: 74, 2: 32, 3: 16})
    selection = [c for c in cases if c['toolSelection']]
    making = [by_id[cid] for cid in TOOL_MAKING]
    _check('tool selection and making', [c['id'] for c in making if c['toolSelection']], ['MTC-L2'])
    _check('team sizes', Counter(_team_size(c['roster']) for c in cases), {1: 193, 2: 49, 3: 3, 4: 1})
    goals = [c for c in cases if not c['exit']]
    goal_sets = [[c for c in goals if c['passed'][i]] for i in range(3)] + [goals]

    # The same goals can be matched to several exits. Count joint passes by exit
    # first, then collapse successful exits separately for each system.
    matched = [c for c in cases if c['matches']]
    joint = {c['id']: _joint_passes(c, [by_id[g] for g in c['matches']]) for c in matched}
    exit_sets = [[c for c in matched if joint[c['id']][i]] for i in range(3)] + [matched]
    groups = [{_match_key(c) for c in group} for group in exit_sets]
    _check('groups passed by all three systems', len(set.intersection(*groups[:3])), 1)
    shelf = by_id['H1S-06']
    _check('H1S-06 exits', shelf['passed'], [True, True, True, False, False, False])
    _check('H1S-06 goal passes', sum(sum(by_id[g]['passed']) for g in shelf['matches']), 0)

    data = {
        'pass_counts': [histogram[i] for i in (1, 2, 3)],
        'selection': [sum(any(c['passed']) for c in selection), len(selection)],
        'making': [sum(any(c['passed']) for c in making), len(making)],
        'rosters': [_coverage(group, False) for group in goal_sets],
        'controlled': [_coverage(group, True) for group in goal_sets],
        'joint': [len(group) for group in exit_sets],
        'grouped': list(map(len, groups)),
        'shelf_goals': shelf['matches'],
    }
    _check('discussion', data, {
        'pass_counts': [74, 32, 16], 'selection': [26, 48], 'making': [0, 2],
        'rosters': [9, 8, 2, 14], 'controlled': [4, 3, 1, 11],
        'joint': [5, 3, 4, 17], 'grouped': [3, 3, 3, 13], 'shelf_goals': ['H1S-02', 'H1S-07.P4'],
    })
    return data


def _check_paper(cases, criteria):
    # Sample size, pass counts for the three frozen-policy systems, and
    # mean native scores × 100 through Gemini. The last two models score zero.
    groups = defaultdict(list)
    for case in cases:
        groups['all'].append(case)
        groups['exits' if case['exit'] else 'goals'].append(case)
        groups[case['category']].append(case)
        if not case['exit']:
            for level in case['levels']:
                groups[level].append(case)
    expected = {
        'all':        (246, 96, 63, 27, 39.78, 27.41, 11.44, 0.05),
        'goals':      (224, 86, 51, 15, 39.22, 24.74,  7.21, 0.06),
        'exits':      (22,  10, 12, 12, 45.45, 54.55, 54.55, 0.00),
        'access':     (54,  21, 15, 14, 41.47, 30.96, 25.93, 0.02),
        'transport':  (63,  22, 13,  4, 35.08, 23.93,  7.74, 0.05),
        'contact':    (53,  23, 12,  4, 43.40, 22.64,  7.55, 0.00),
        'deformable': (31,  13,  7,  2, 41.94, 22.58,  6.45, 0.00),
        'planning':   (30,   5,  5,  1, 16.67, 16.67,  3.33, 0.00),
        'dynamic':    (15,  12, 11,  2, 82.40, 77.53, 15.13, 0.60),
        'L1':         (224, 86, 51, 15, 39.22, 24.74,  7.21, 0.06),
        'L2':         (208, 81, 45, 13, 39.83, 23.76,  6.80, 0.06),
        'L3':         (58,  27, 10,  2, 47.07, 19.70,  3.45, 0.00),
    }
    for name, target in expected.items():
        group = groups[name]
        passes = [sum(c['passed'][i] for c in group) for i in range(3)]
        scores = [round(100 * mean(c['scores'][i] for c in group), 2) for i in range(4)]
        _check(name, (len(group), *passes, *scores), target)

    _check('families', len({c['family'] for c in cases}), 29)
    _check('passes', [sum(col) for col in zip(*(c['passed'] for c in cases))], [96, 63, 27, 0, 0, 0])
    partial = [sum(c['scores'][i] > 0 and not c['passed'][i] for c in cases) for i in range(len(MODELS))]
    _check('partial credit', partial, [7, 18, 6, 3, 0, 0])
    _check('passes below full credit',
           [(c['id'], m, c['scores'][i]) for c in cases for i, m in enumerate(MODELS)
            if c['passed'][i] and c['scores'][i] < 1], [('H1S-01', 'Astra 6.3', 0.35)])
    _check('any pass', sum(any(c['passed']) for c in cases), 122)
    _check('zero credit', sum(not any(c['scores']) for c in cases), 113)
    goals = groups['goals']
    _check('difficulty tags', Counter(tuple(g['levels']) for g in goals),
           {('L1',): 12, ('L1', 'L2'): 154, ('L1', 'L2', 'L3'): 54, ('L1', 'L3'): 4})
    singles = Counter(g['roster'] for g in goals if not g['team'])
    _check('single robots', singles, {'G1': 112, 'R1': 26, 'Stretch 3': 25, 'A3': 8, 'UR10e': 5})
    matches = [gid for c in cases for gid in c['matches']]
    _check('matched goals', (len(matches), len(set(matches))), (47, 33))

    # Each bit indicates a pass by Astra 6.3, Fable 5.2 and Astra 6, respectively.
    overlap = {
        'all':     {'111': 16, '110': 24, '101': 7, '100': 49, '011': 1, '010': 22, '001': 3, '000': 124},
        'tools':   {'111': 3, '110': 4, '101': 1, '100': 13, '010': 5, '000': 22},
        'rosters': {'111': 2, '110': 5, '100': 2, '010': 1, '000': 4},
        'joint':   {'111': 1, '101': 2, '100': 2, '010': 2, '001': 1, '000': 9},
    }
    for label, group in zip(overlap, [cases, *criteria]):
        counts = Counter(''.join('1' if p else '0' for p in x['passed'][:3]) for x in group)
        _check(f'{label} overlap', counts, overlap[label])


def benchmark_data(site):
    cases = _cases(site)
    criteria = _criteria(cases)
    _check_paper(cases, criteria)
    return {'models': MODELS, 'cases': cases, 'criteria': criteria}
