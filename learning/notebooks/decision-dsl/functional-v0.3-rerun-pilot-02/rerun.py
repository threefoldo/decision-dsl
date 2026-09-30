"""functional-v0.3 on pilot 02's frozen records (functional-v0.2-pilot-02/data/phase1 + phase2). Nothing is re-extracted.

The only change to the records is mechanical: each fact gets (turn N), the turn of the evidence it cites.

    python3 rerun.py pfg-donation-v3            # pilot 02's phase 2 -> data/pfg-donation-v3/
    python3 rerun.py pfg-donation-v3 fresh      # this folder's phase 2 (PHASE2.md) -> data/pfg-donation-v3-fresh/
"""
import importlib.util
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent / 'functional-v0.2-pilot-02'
spec = importlib.util.spec_from_file_location('pilot', PILOT / 'pipeline.py')
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
RUNTIME = HERE.parents[3] / 'lib/representation/functional-v0.3'


def program(rec, lib):
    """pilot 02's program, with each fact's turn."""
    ev = {e.get('id'): e for e in rec.get('evidence', [])}
    text = P.program(rec, lib)
    out = []
    for line in text.split('\n'):
        if line.lstrip().startswith('(fact '):
            eid = line.split('(evidence ', 1)[1].split(')', 1)[0]
            t = ev.get(eid, {}).get('turn')
            if isinstance(t, int):
                line = line.replace(f'(evidence {eid})', f'(evidence {eid}) (turn {t})', 1)
        out.append(line)
    return '\n'.join(out)


def run(lib, fresh=False):
    ids = json.loads((PILOT / 'data' / 'ids.json').read_text())['ids']
    ph1, ph2 = P.lines(PILOT / 'data' / 'phase1'), P.lines((HERE if fresh else PILOT) / 'data' / 'phase2')
    out = HERE / 'data' / (lib + ('-fresh' if fresh else ''))
    (out / 'programs').mkdir(parents=True, exist_ok=True)
    results = []
    for cid in ids:
        rec = {**ph1[cid], **{k: ph2[cid].get(k, []) for k in ('facts', 'targets', 'statements', 'gaps', 'carried')}, 'id': cid}
        text = program(rec, lib)
        (out / 'programs' / f'{cid}.dsl').write_text(text)
        r = subprocess.run(['racket', str(RUNTIME / 'run.rkt')], input=text, capture_output=True, text=True, cwd=RUNTIME).stdout
        results.append({'id': cid, 'run': json.loads(r) if r.strip() else {'status': 'rejected'}})
    with (out / 'results.jsonl').open('w') as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    ok = [r for r in results if r['run'].get('status') == 'ok']
    stated = [r for r in ok if r['run']['binding_statement']]
    plain = lambda c: c['status'] == 'consistent' and not c['assumes']
    s = {
        'programs the runtime accepts': len(ok), 'with a statement of the choice': len(stated),
        'explained': sum(r['run']['consistent_chains'] > 0 for r in stated),
        'explained without an uncertain reading': sum(any(plain(c) for c in r['run']['chains']) for r in stated),
        'of those, the rules pick the stated option alone': sum(any(plain(c) and not c['open_with'] for c in r['run']['chains']) for r in stated),
        'chains that weigh a reason for against an earlier reason against': sum(any(st['rule'] == 'take-despite-an-earlier-reason-against' for st in c['steps']) for r in ok for c in r['run']['chains']),
        'distinct paths': sum(len(r['run']['chains']) for r in ok),
        'person facts per chain': dict(Counter(c['person_facts'] for r in ok for c in r['run']['chains'])),
    }
    (out / 'summary.json').write_text(json.dumps(s, indent=1) + '\n')
    print(json.dumps(s, indent=1))
    for r in results:
        if r['run'].get('status') != 'ok':
            print('  ', r['id'], r['run'].get('reason', '')[:200])


if __name__ == '__main__':
    run(sys.argv[1], len(sys.argv) > 2 and sys.argv[2] == 'fresh')
