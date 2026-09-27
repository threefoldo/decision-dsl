"""Run the grammar search-v0.4 conformance tests: each tests/NN-*.dsl states its expected result in `; expect-...:` lines.

Run from anywhere: python3 tests/run_tests.py. Programs are run from the search-v0.4 folder, so paths in them
(tests/data/..., tests/libraries/...) are relative to it.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent


def expectations(text):
    return {k: v.strip() for k, v in re.findall(r'^; expect-([\w-]+):(.*)$', text, re.M)}


def check(result, want):
    problems = []
    if result['status'] != want['status']:
        return [f"status {result['status']} ({result.get('reason', '')}), expected {want['status']}"]
    if 'reason' in want and want['reason'] not in result.get('reason', ''):
        problems.append(f"reason {result.get('reason')!r} lacks {want['reason']!r}")
    decisions = result.get('decisions', [])
    if 'answers' in want:
        got = ' '.join(d.get('answer') or 'none' for d in decisions)
        if 'observed' in (decisions[0] if decisions else {}):
            got = None  # an explain run has no answers; answers are checked on the prediction run
        elif got != want['answers']:
            problems.append(f'answers {got}, expected {want["answers"]}')
    if 'rule-status' in want:
        statuses = [c.get('status', '') for d in decisions for c in d.get('rules', d.get('candidates', []))]
        if not any(want['rule-status'] in s for s in statuses):
            problems.append(f'no rule status contains {want["rule-status"]!r}: {statuses}')
    if 'outcome' in want and [d.get('outcome') for d in decisions] != [want['outcome']] * len(decisions):
        problems.append(f"outcomes {[d.get('outcome') for d in decisions]}, expected {want['outcome']}")
    if 'note' in want and not all(want['note'] in d.get('note', '') for d in decisions):
        problems.append(f"notes {[d.get('note') for d in decisions]} lack {want['note']!r}")
    return problems


def run(text):
    out = subprocess.run(['racket', str(HERE / 'run.rkt')], input=text, capture_output=True, text=True, cwd=HERE)
    return json.loads(out.stdout)


failed = 0
for path in sorted((HERE / 'tests').glob('[0-9][0-9]-*.dsl')):
    text = path.read_text()
    want = expectations(text)
    program = re.split(r'^\(explain ', text, flags=re.M)[0]
    problems = check(run(text), want)
    if 'answers' in want and '(explain ' in text:   # answers come from the prediction alone
        problems += check(run(program), {'status': 'ok', 'answers': want['answers']})
    failed += bool(problems)
    print(('FAIL ' if problems else 'ok   ') + path.name + ''.join('\n     ' + p for p in problems))
print(f'{failed} failed' if failed else 'all passed')
sys.exit(1 if failed else 0)
