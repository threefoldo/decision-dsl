"""Step 4 of process test 02: check the freeze, then extract the hidden answers and score against the pass mark."""
import csv
import hashlib
import io
import json
import math
import statistics
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
lines = (HERE / 'FROZEN-BEFORE-OUTCOMES.sha256').read_text().splitlines()[1:]
for line in lines[:-1]:
    digest, path = line.split(maxsplit=1)
    if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != digest:
        sys.exit(f'freeze broken: {path}')
listing = subprocess.run(['bash', '-c', 'sha256sum learning/notebooks/decision-dsl/process-test-02/programs/*/*.dsl'],
                         cwd=ROOT, capture_output=True, text=True).stdout
if hashlib.sha256(listing.encode()).hexdigest() != lines[-1].split()[0]:
    sys.exit('freeze broken: programs')
print('freeze intact:', len(lines), 'entries')

import write_programs as wp                      # reuse the row reader; nothing is rewritten
sample = {m['row']: m for m in json.loads((HERE / 'data' / 'sample.json').read_text())}
text_code = {v: k for k, v in wp.STATEMENTS.items()}
actual = {}
for i, country, answers in wp.rows():
    if i in sample:
        a = dict(zip(wp.CODES, answers))
        actual[i] = {h: int(a[h]) for h in sample[i]['hidden']}
(HERE / 'data' / 'outcomes.json').write_text(json.dumps(actual, indent=0) + '\n')

pred = json.loads((HERE / 'data' / 'predictions.json').read_text())
per = {'H1': [], 'G': []}
cells = []
for i in sample:
    for h in ('H1', 'G'):
        hits = 0
        for label, ans, by, note in pred[f'{h}/{i}']:
            code = text_code[label]
            y = actual[i][code]
            p = int(ans) if ans is not None else None
            hits += p == y
            cells.append({'row': i, 'program': h, 'item': code, 'pred': p, 'actual': y, 'by': by})
        per[h].append(hits)
diff = [a - b for a, b in zip(per['H1'], per['G'])]
m, sd = statistics.mean(diff), statistics.stdev(diff)
ci = (m - 1.96 * sd / math.sqrt(len(diff)), m + 1.96 * sd / math.sqrt(len(diff)))


def score(sel):
    xs = [c for c in cells if sel(c)]
    return {'n': len(xs), 'exact': sum(c['pred'] == c['actual'] for c in xs),
            'within_one': sum(c['pred'] is not None and abs(c['pred'] - c['actual']) <= 1 for c in xs),
            'no_answer': sum(c['pred'] is None for c in xs)}


res = {'H1': score(lambda c: c['program'] == 'H1'), 'G': score(lambda c: c['program'] == 'G'),
       'H1 where the related statement answered': score(lambda c: c['program'] == 'H1' and c['by'] == 'use-the-related-statement'),
       'G on those same items': None,
       'per_respondent_difference': {'mean': m, 'ci95': ci, 'n': len(diff)}}
rel = {(c['row'], c['item']) for c in cells if c['program'] == 'H1' and c['by'] == 'use-the-related-statement'}
res['G on those same items'] = score(lambda c: c['program'] == 'G' and (c['row'], c['item']) in rel)
res['pass'] = res['H1']['exact'] > res['G']['exact'] and ci[0] > 0
res['other_H1'] = [c for c in cells if c['program'] == 'H1' and c['by'] not in ('use-the-related-statement', 'side-with-the-group')]
(HERE / 'data' / 'results.json').write_text(json.dumps(res, indent=1) + '\n')
print(json.dumps(res, indent=1))
