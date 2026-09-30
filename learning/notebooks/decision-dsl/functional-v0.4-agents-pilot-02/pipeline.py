"""functional-v0.4 pilot: one agent per pipeline step, Claude as manager. No outcome is read.

The same 20 conversations as functional-v0.2-pilot-02 (data/inputs links there), extracted afresh by the agents:
    data/evidence/  decision-evidence       (steps 1-2, library-blind)
    data/functions/ decision-function       (step 3, library-blind)
    data/case/      decision-case-knowledge (step 4, CASE.md)
    data/review/    decision-trace-review   (step 7)
    decisions.jsonl the manager's decisions (conflicts and ambiguities)

    python3 pipeline.py run pfg-donation-v4    # merge, check, assemble, run -> data/pfg-donation-v4/
"""
import importlib.util
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('p2', HERE.parent / 'functional-v0.2-pilot-02' / 'pipeline.py')
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
RUNTIME = HERE.parents[3] / 'lib/representation/functional-v0.4'
P.RUNTIME = RUNTIME


def program(rec, lib):
    """The v0.2 pilots' program, with each fact's turn from its evidence."""
    ev = {e.get('id'): e for e in rec.get('evidence', [])}
    out = []
    for line in P.program(rec, lib).split('\n'):
        if line.lstrip().startswith('(fact '):
            eid = line.split('(evidence ', 1)[1].split(')', 1)[0]
            t = ev.get(eid, {}).get('turn')
            if isinstance(t, int):
                line = line.replace(f'(evidence {eid})', f'(evidence {eid}) (turn {t})', 1)
        out.append(line)
    return '\n'.join(out)


def run(lib):
    preds = P.library(lib)
    convs = {json.loads(l)['id']: json.loads(l)['conversation'] for f in (HERE / 'data' / 'inputs').glob('*.jsonl') for l in f.open()}
    ids = json.loads((HERE / 'data' / 'ids.json').read_text())['ids']
    ev, fn, ck = (P.lines(HERE / 'data' / d) for d in ('evidence', 'functions', 'case'))
    out = HERE / 'data' / lib
    (out / 'programs').mkdir(parents=True, exist_ok=True)
    results = []
    for cid in ids:
        if cid not in ev or cid not in fn or cid not in ck:
            results.append({'id': cid, 'problems': ['a step is missing']})
            continue
        rec = {**ev[cid], 'functions': fn[cid].get('functions', []),
               **{k: ck[cid].get(k, []) for k in ('facts', 'targets', 'statements', 'gaps', 'carried')}, 'id': cid}
        text = program(rec, lib)
        (out / 'programs' / f'{cid}.dsl').write_text(text)
        r = subprocess.run(['racket', str(RUNTIME / 'run.rkt')], input=text, capture_output=True, text=True, cwd=RUNTIME).stdout
        results.append({'id': cid, 'problems': P.check(rec, convs[cid], preds), 'run': json.loads(r) if r.strip() else {'status': 'rejected'}})
    with (out / 'results.jsonl').open('w') as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    ok = [r for r in results if r.get('run', {}).get('status') == 'ok']
    stated = [r for r in ok if r['run']['binding_statement']]
    cons = lambda r: [c for c in r['run']['chains'] if c['status'] == 'consistent']
    s = {
        'records with a problem': sum(bool(r.get('problems')) for r in results),
        'programs the runtime accepts': len(ok), 'with a statement of the choice': len(stated),
        'explained': sum(bool(cons(r)) for r in stated),
        'explained without an uncertain reading': sum(any(not c['assumes'] for c in cons(r)) for r in stated),
        'the rules pick the stated option alone': sum(any(not c['assumes'] and not c['open_with'] for c in cons(r)) for r in stated),
        'decisions with chains to different options': sum(len({c['option'] for c in r['run']['chains']}) > 1 for r in ok),
        'distinct paths': sum(len(r['run']['chains']) for r in ok),
        'person facts per consistent chain': dict(Counter(c['person_facts'] for r in ok for c in cons(r))),
        'facts by category': dict(Counter(x.get('category') for c in ck.values() for x in c.get('facts', []))),
    }
    (out / 'summary.json').write_text(json.dumps(s, indent=1) + '\n')
    print(json.dumps(s, indent=1))
    for r in results:
        if r.get('problems') or r.get('run', {}).get('status') != 'ok':
            print('  ', r['id'], r.get('problems', [])[:3], r.get('run', {}).get('reason', '')[:160])


if __name__ == '__main__':
    run(sys.argv[2])
