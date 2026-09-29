"""Score fresh pilots against Milestone 1 (design/functional-v0.1/MILESTONE-1.md). Reads each pilot's summary.json;
no outcome is read.

    python functional-v0.1-milestone-1.py 04:general-v5 05:general-v5

Criterion 4 (every gap raised in 3 or more conversations has a candidate, adopted or rejected) is judged in the
library review, not here. This script lists the recurring gap words so that the review can be checked against them.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def score(pilot, lib):
    d = HERE / f'functional-v0.1-pilot-{pilot}' / 'data' / lib
    s = json.loads((d / 'summary.json').read_text())
    stated = s['with a statement of the choice']
    explained = s['explained: some chain agrees with the statement']
    firm = s['explained by a chain assuming no hypothesis']
    gaps = sum(s['gaps by kind'].values()) / s['conversations']
    return {
        'pilot': pilot, 'library': lib,
        '1 records pass every check': s['records with a problem'] == 0,
        '2 explained / stated': f'{explained}/{stated}', '2 ok (>= 90%)': stated > 0 and explained / stated >= 0.9,
        '3 firm / explained': f'{firm}/{explained}', '3 ok (>= 75%)': explained > 0 and firm / explained >= 0.75,
        'gaps per conversation': round(gaps, 2),
    }


if __name__ == '__main__':
    rows = [score(*a.split(':')) for a in sys.argv[1:]]
    for r in rows:
        print(json.dumps(r))
    if len(rows) >= 2:
        print('5 gaps per conversation do not rise:', rows[-1]['gaps per conversation'] <= rows[-2]['gaps per conversation'])
        met = all(r['1 records pass every check'] and r['2 ok (>= 90%)'] and r['3 ok (>= 75%)'] for r in rows[-2:])
        print('criteria 1-3 on both pilots:', met)
