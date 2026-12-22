"""Extract only the public Astra 6.3 results from the 2026-12-21 archive."""
import argparse
import csv
import hashlib
import io
from pathlib import Path
from zipfile import ZipFile

CONTENT = Path(__file__).resolve().parents[1] / 'site/content'
AGGREGATE = 'RoboScopeBench-20261221/all-model-cases.csv'
SHA256 = 'f46e84174362784e1a32f62f6e26eb4cdfcab340fd0300e1dbcf0a291d782417'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    args = parser.parse_args()
    with ZipFile(args.archive) as archive:
        data = archive.read(AGGREGATE)
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError('Unexpected aggregate. Check the 2026-12-21 snapshot.')

    with (CONTENT / 'benchmark-rosters.csv').open(encoding='utf-8-sig', newline='') as stream:
        expected = {r['case'] for r in csv.DictReader(stream)}
    results = {}
    for row in csv.DictReader(io.StringIO(data.decode('utf-8-sig'))):
        if row['model'] != 'GPT-6.3-Astra':
            continue
        cid = row['case']
        if cid in results or row['valid'] != 'True':
            raise ValueError(f'Duplicate or invalid evaluation for {cid}')
        # Pass flags are independent of score. Retain all wall-clock timeouts as zeros.
        results[cid] = row['native_score'], row['success']
    if len(results) != 246 or results.keys() != expected:
        raise ValueError('Astra 6.3 results must cover the 246 published configurations')

    with (CONTENT / 'astra63-results.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['case', 'score', 'pass'])
        writer.writerows((cid, *results[cid]) for cid in sorted(results))


if __name__ == '__main__':
    main()
