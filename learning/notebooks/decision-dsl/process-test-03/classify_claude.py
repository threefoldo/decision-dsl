"""Step 5 of process test 03, done by Claude subagents in place of the API (whose credit ran out): classify each
what-if disagreement (outcome-blind). Same cases, same causes and same prompt text as classify.py.

    python classify_claude.py prepare   # data/claude/classify/INSTRUCTIONS.md and inputs/cls-NNN.jsonl
    python classify_claude.py collect   # outputs/cls-*.jsonl -> data/disagreements.jsonl
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

import classify as c

HERE = Path(__file__).resolve().parent
D = HERE / 'data' / 'claude' / 'classify'
SIZE = 25
FIELDS = ('id', 'field', 'from', 'value', 'expect', 'result', 'by')


def cases():
    programs = {json.loads(l)['id']: json.loads(l) for l in (HERE / 'data' / 'programs-run1.jsonl').open()}
    out = []
    for l in (HERE / 'data' / 'execution.jsonl').open():
        r = json.loads(l)
        for w in r.get('whatifs', []):
            if w.get('agrees') is False:
                out.append({**w, 'id': r['id'], 'account': c.account(programs[r['id']]), 'program': programs[r['id']]['program']})
    return out if len(out) <= 400 else random.Random(20260929).sample(out, 400)


def prepare():
    (D / 'inputs').mkdir(parents=True, exist_ok=True)
    (D / 'outputs').mkdir(exist_ok=True)
    (D / 'INSTRUCTIONS.md').write_text(
        c.PROMPT.replace('Reply with JSON only: {"cause": "...", "explanation": "one or two sentences"}',
                         'For each case in your input file (one JSON line: {"key": ..., "case": "..."}), write one JSON '
                         'line: {"key": ..., "cause": "...", "explanation": "one or two sentences"}'))
    cs = cases()
    for n in range(0, len(cs), SIZE):
        with (D / 'inputs' / f'cls-{n // SIZE:03d}.jsonl').open('w') as f:
            for k, case in enumerate(cs[n:n + SIZE], n):
                body = (f'ACCOUNT: {case["account"]}\n\nPROGRAM:\n{case["program"]}\n\nWHAT-IF: change {case["field"]} from '
                        f'{case["from"]} to {case["value"]}; the account expects {case["expect"]}.\n\nRESULT: the changed '
                        f'program gives {case["result"]}, decided by the rule {case["by"]}.')
                f.write(json.dumps({'key': k, 'case': body, **{x: case[x] for x in FIELDS}}, ensure_ascii=False) + '\n')
    print(len(cs), 'cases in', -(-len(cs) // SIZE), 'batches')


def collect():
    meta, got = {}, {}
    for f in sorted((D / 'inputs').glob('cls-*.jsonl')):
        for l in f.open():
            r = json.loads(l)
            meta[r['key']] = {x: r[x] for x in FIELDS}
    for f in sorted((D / 'outputs').glob('cls-*.jsonl')):
        for l in f.open():
            if l.strip():
                r = json.loads(l)
                got[r['key']] = r
    allowed = {'translation-error', 'expressiveness-gap', 'ambiguous-account', 'other'}
    out = []
    for k, m in sorted(meta.items()):
        r = got.get(k, {})
        cause = r.get('cause') if r.get('cause') in allowed else 'unclassified'
        out.append({**m, 'cause': cause, 'explanation': r.get('explanation', 'no output line')})
    with (HERE / 'data' / 'disagreements.jsonl').open('w') as f:
        for o in out:
            f.write(json.dumps(o, ensure_ascii=False) + '\n')
    print(len(out), 'classified:', dict(Counter(o['cause'] for o in out)))


if __name__ == '__main__':
    {'prepare': prepare, 'collect': collect}[sys.argv[1]]()
