"""Pilot 03 steps 5–7 (the same as pilot 02's): merge each conversation's phase-1 record (evidence, functions) and phase-2 record (facts,
targets, gaps); check, assemble, run on the library, and summarize. The checks and program assembly are pilot 01's
(`../functional-v0.1-pilot-01/pipeline.py`), unchanged. New here: phase 2 may only cite phase-1 evidence and
functions, and the summary counts rules that rule an option out (the runtime's `eliminations`). Reads no outcome.

    python pipeline.py general-v3 phase2
"""
import importlib.util
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIBNAME = sys.argv[1] if len(sys.argv) > 1 else 'general-v2'
PHASE2_DIR = sys.argv[2] if len(sys.argv) > 2 else 'phase2'
_argv, sys.argv = sys.argv, ['pipeline.py', LIBNAME]          # pilot 01's module reads its library from argv
_spec = importlib.util.spec_from_file_location('p1', HERE.parent / 'functional-v0.1-pilot-01' / 'pipeline.py')
p1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p1)
sys.argv = _argv


def lines(folder):
    return {str(json.loads(l)['id']): json.loads(l) for f in sorted(folder.glob('*.jsonl')) for l in f.open() if l.strip()}


if __name__ == '__main__':
    convs = {json.loads(l)['id']: json.loads(l)['conversation'] for f in (HERE / 'data' / 'inputs').glob('*.jsonl') for l in f.open()}
    ids = json.loads((HERE / 'data' / 'ids.json').read_text())['ids']
    ph1, ph2 = lines(HERE / 'data' / 'phase1'), lines(HERE / 'data' / PHASE2_DIR)
    out = HERE / 'data' / (LIBNAME if PHASE2_DIR in ('phase2', f'phase2-{LIBNAME}') else f'{LIBNAME}-{PHASE2_DIR}')   # never overwrite another run
    (out / 'programs').mkdir(parents=True, exist_ok=True)
    results, recs = [], {}
    for cid in ids:
        if cid not in ph1 or cid not in ph2:
            results.append({'id': cid, 'problems': [f'missing phase {"1" if cid not in ph1 else "2"}']})
            continue
        rec = {**ph1[cid], **{k: ph2[cid].get(k, []) for k in ('facts', 'targets', 'gaps', 'carried')}, 'id': cid,
               'notes': {'phase1': ph1[cid].get('notes', ''), 'phase2': ph2[cid].get('notes', '')}}
        recs[cid] = rec
        problems = p1.check(rec, convs[cid])
        extra = set(e.get('id') for e in ph2[cid].get('evidence', [])) | set(f.get('id') for f in ph2[cid].get('functions', []))
        if extra:
            problems.append(f'phase 2 wrote evidence or functions: {sorted(extra)}')
        text = p1.program(rec)
        (out / 'programs' / f'{cid}.dsl').write_text(text)
        results.append({'id': cid, 'problems': problems, 'run': p1.run(text)})
    with (out / 'results.jsonl').open('w') as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    ok = [r for r in results if r.get('run', {}).get('status') == 'ok']
    in_chains = Counter(s['rule'] for r in ok for c in r['run']['chains'] for s in c['steps'])
    in_elims = Counter(s['rule'] for r in ok for e in r['run']['eliminations'] for s in e['steps'])
    firm = lambda r: [c for c in r['run']['chains'] if not c['assumes']]
    summary = {
        'conversations': len(ids), 'with both phases': len(recs),
        'records with a problem': sum(bool(r.get('problems')) for r in results),
        'programs the runtime accepts': len(ok),
        'reach any option': sum(bool(r['run']['chains']) for r in ok),
        'reach an option with no hypothesis assumed': sum(bool(firm(r)) for r in ok),
        'targets': sum(len(r['run']['targets']) for r in ok),
        'targets reproduced by a chain': sum(t['reproduced_by'] > 0 for r in ok for t in r['run']['targets']),
        'donate targets (amount not stated)': sum(t.get('option') == 'donate' for c in recs.values() for t in c.get('targets', [])),
        'donate targets reproduced': sum(any(c['option'].startswith('donate') for c in r['run']['chains'])
                                         for r in ok for t in recs[r['id']].get('targets', []) if t.get('option') == 'donate'),
        'with a statement of the choice': sum(r['run']['binding_statement'] is not None for r in ok),
        'explained: some chain agrees with the statement': sum(r['run']['binding_statement'] is not None and r['run']['consistent_chains'] > 0 for r in ok),
        'explained by a chain assuming no hypothesis': sum(r['run']['binding_statement'] is not None and any(c['status'] == 'consistent' and not c['assumes'] for c in r['run']['chains']) for r in ok),
        'chains excluded for contradicting the statement': sum(c['status'] != 'consistent' for r in ok for c in r['run']['chains']),
        'rival chains to different options': sum(sum(x['chains'] > 0 for x in r['run']['reachable']) > 1 for r in ok),
        'predictions': dict(Counter(str(r['run']['prediction']['answer']) for r in ok)),
        'rules in chains to a choice': dict(in_chains.most_common()),
        'rules that ruled an option out': dict(in_elims.most_common()),
        'rules used nowhere': [x for x in p1.RULES if x not in in_chains and x not in in_elims],
        'blocked needs': dict(Counter(n for r in ok for b in r['run']['blocked_rules'] for n in b['needs']).most_common()),
        'gaps by kind': dict(Counter(g.get('kind') for c in recs.values() for g in c.get('gaps', []))),
        'facts by predicate': dict(Counter(re.match(r'\((\S+)', x['atom']).group(1) for c in recs.values() for x in c.get('facts', []) if x.get('atom', '').startswith('(')).most_common()),
        'hypothesis facts': sum(bool(x.get('hypothesis')) for c in recs.values() for x in c.get('facts', [])),
    }
    (out / 'summary.json').write_text(json.dumps(summary, indent=1) + '\n')
    print(json.dumps(summary, indent=1))
