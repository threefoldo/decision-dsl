"""Step 4 of the process-v0.1 test: check the freeze, then extract outcomes and score against the pass mark.

Writes data/outcomes.json and data/results.json. The pass mark is the one written in design/process-v0.1/DESIGN.md.
"""
import collections
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]

# 1. the freeze must be intact before any outcome is read
lines = (HERE / 'FROZEN-BEFORE-OUTCOMES.sha256').read_text().splitlines()[1:]
for line in lines[:-1]:
    digest, path = line.split(maxsplit=1)
    if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != digest:
        sys.exit(f'freeze broken: {path}')
listing = subprocess.run(['bash', '-c', 'sha256sum learning/notebooks/decision-dsl/process-test-01/programs/*/*.dsl'],
                         cwd=ROOT, capture_output=True, text=True).stdout
if hashlib.sha256(listing.encode()).hexdigest() != lines[-1].split()[0]:
    sys.exit('freeze broken: programs')
print('freeze intact:', len(lines), 'entries')

# 2. outcomes
import importlib.util
spec = importlib.util.spec_from_file_location('b2', HERE.parent / 'batch-02' / 'prepare_batch.py')
b2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b2)
conv, _, _ = b2.p4g_frames()
ids = [json.loads(l)['id'] for l in (HERE / 'data' / 'inputs.jsonl').open()]
outcome = {}
for cid in ids:
    m = conv[cid]['meta'] if 'meta' in conv[cid] else conv[cid]
    outcome[cid] = 'donate-as-said' if (m['donation_ee'] or 0) > 0 else 'give-nothing'
(HERE / 'data' / 'outcomes.json').write_text(json.dumps(outcome, indent=0) + '\n')

# 3. scores
pred = json.loads((HERE / 'data' / 'predictions.json').read_text())
readings = [json.loads(l) for l in (HERE / 'data' / 'readings.jsonl').open()]
facts = {(r['id'], r['run']): r['facts'] for r in readings}
n = len(ids)
donated = [outcome[i] == 'donate-as-said' for i in ids]


def acc(p):
    return sum(p[i] == outcome[i] for i in ids)


def rate(sel):
    xs = [outcome[i] == 'donate-as-said' for i in sel]
    return (sum(xs), len(xs))


def diff_ci(a, b):
    (x1, n1), (x2, n2) = a, b
    p1, p2 = x1 / n1, x2 / n2
    se = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    return p1 - p2, (p1 - p2 - 1.96 * se, p1 - p2 + 1.96 * se)


P = {h: {i: pred[f'{h}/{i}'][0] for i in ids} for h in ('H1', 'H2')}
P['baseline'] = {i: 'donate-as-said' for i in ids}


def h2(f):                           # the H2 rule applied to a set of facts, for the run-2 sensitivity check
    c, r = f['commitment']['value'], f['amount-revised']['value']
    if c == 'refused' or (c != 'none' and (c == 'tentative' or r == 'yes')):
        return 'give-nothing'
    return 'donate-as-said'


P['H2 with run-2 readings'] = {i: h2(facts[(i, 2)]) for i in ids}
res = {'n': n, 'donated': sum(donated), 'accuracy': {k: acc(v) for k, v in P.items()}}
say = [i for i in ids if P['H2'][i] == 'donate-as-said']
nothing = [i for i in ids if P['H2'][i] == 'give-nothing']
d, ci = diff_ci(rate(say), rate(nothing))
res['h2_split'] = {'predicted donate': rate(say), 'predicted give-nothing': rate(nothing), 'difference': d, 'ci95': ci}
res['by_code'] = {f'{field}={v}': rate([i for i in ids if facts[(i, 1)][field]['value'] == v])
                  for field, vals in (('commitment', ('firm', 'tentative', 'refused', 'none')), ('amount-revised', ('yes', 'no')))
                  for v in vals}
res['by_code']['firm and not revised'] = rate([i for i in ids if facts[(i, 1)]['commitment']['value'] == 'firm'
                                               and facts[(i, 1)]['amount-revised']['value'] == 'no'])
res['pass'] = bool(acc(P['H2']) > acc(P['baseline']) and acc(P['H2']) > acc(P['H1']) and ci[0] > 0)
res['misses_H2'] = [{'id': i, 'predicted': P['H2'][i], 'actual': outcome[i],
                     'commitment': facts[(i, 1)]['commitment'], 'amount-revised': facts[(i, 1)]['amount-revised']}
                    for i in ids if P['H2'][i] != outcome[i]]
(HERE / 'data' / 'results.json').write_text(json.dumps(res, indent=1, ensure_ascii=False) + '\n')
print(json.dumps({k: v for k, v in res.items() if k != 'misses_H2'}, indent=1))
print('H2 misses:', collections.Counter((m['predicted'], m['actual']) for m in res['misses_H2']))
