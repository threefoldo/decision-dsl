"""Collect the programs Claude wrote (data/claude/outputs/) and apply generate.py's checks, unchanged, plus the
provenance checks of the pipeline (amendment 2): evidence quoted exactly from the stated turn, every evidence type
checked, functions citing evidence, every function interpreted, every fact set exactly once and matching the program,
what-ifs changing a fact their function set.

Writes data/programs-run1.jsonl and data/programs-run2.jsonl in the same record format as generate.py. Problems are
recorded, never repaired. A conversation with no output line is recorded as missing.
"""
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import generate as g

HERE = Path(__file__).resolve().parent
D = HERE / 'data' / 'claude'
MODEL = 'claude-opus-5-5 (Claude Code subagent)'
INSTR_SHA = __import__('hashlib').sha256((D / 'INSTRUCTIONS.md').read_bytes()).hexdigest()
items = {json.loads(l)['id']: json.loads(l) for l in (HERE / 'data' / 'inputs.jsonl').open()}


def load(prefix):
    out, bad = {}, []
    for f in sorted((D / 'outputs').glob(prefix + '-*.jsonl')):
        for n, line in enumerate(f.open(), 1):
            if not line.strip():
                continue
            try:
                r = json.loads(line)
                out[str(r['id'])] = r
            except Exception as e:
                bad.append(f'{f.name}:{n}: {e}')
    return out, bad


TYPES = {'task', 'behaviour', 'verbal', 'order', 'context', 'intervention', 'cross-case', 'exception'}
STATUS = {'supported', 'hypothesis', 'resolved'}
GAPS = {'vocabulary', 'rule', 'grammar'}
OPTIONS = {'donate', 'give-nothing'}


def provenance(r, turns, facts):
    """Problems with the evidence → function → fact chain. `turns`: the persuadee's turns, normalized, numbered from 1."""
    p = []
    ev = {e.get('id'): e for e in r.get('evidence', [])}
    if len(ev) != len(r.get('evidence', [])):
        p.append('evidence: duplicate id')
    for e in ev.values():
        if e.get('type') not in TYPES:
            p.append(f'evidence {e.get("id")}: type {e.get("type")} not allowed')
        t = e.get('turn')
        if t is not None:
            if not isinstance(t, int) or not 1 <= t <= len(turns):
                p.append(f'evidence {e.get("id")}: turn {t} out of range')
            elif g.norm(e.get('words', '')) not in turns[t - 1]:
                where = [i + 1 for i, x in enumerate(turns) if g.norm(e.get('words', '')) in x]
                p.append(f'evidence {e.get("id")}: words not in turn {t}' + (f' (found in {where})' if where else ' (not found)'))
    unknown = r.get('unknown', [])
    if not all(isinstance(u, str) for u in unknown):
        p.append('unknown: not a list of type names')
        unknown = [u if isinstance(u, str) else str(u.get('type')) if isinstance(u, dict) else '' for u in unknown]
    missing = TYPES - {e.get('type') for e in ev.values()} - set(unknown)
    if missing:
        p.append(f'evidence types neither found nor unknown: {sorted(missing)}')
    fn = {f.get('id'): f for f in r.get('functions', [])}
    for f in fn.values():
        if f.get('status') not in STATUS:
            p.append(f'function {f.get("id")}: status {f.get("status")} not allowed')
        if f.get('favours') not in OPTIONS | {None}:
            p.append(f'function {f.get("id")}: favours {f.get("favours")} not allowed')
        if not f.get('evidence') or any(x not in ev for x in f['evidence']):
            p.append(f'function {f.get("id")}: cites no evidence or unknown ids {f.get("evidence")}')
    interp = {i.get('function'): i for i in r.get('interpretation', [])}
    for fid in fn.keys() - interp.keys():
        p.append(f'function {fid}: not interpreted')
    set_by = {}
    for i in r.get('interpretation', []):
        if i.get('function') not in fn:
            p.append(f'interpretation of unknown function {i.get("function")}')
        for x in i.get('facts', []):
            set_by.setdefault(x.get('field'), []).append((i.get('function'), x))
        for rule in i.get('rules', []):
            if rule not in g.RULES:
                p.append(f'{i.get("function")}: rule {rule} not in the library')
        for gap in i.get('gaps', []):
            if gap.get('kind') not in GAPS:
                p.append(f'{i.get("function")}: gap kind {gap.get("kind")} not allowed')
            if gap.get('kind') == 'vocabulary' and gap.get('field') is None:
                p.append(f'{i.get("function")}: vocabulary gap names no field')
            # a vocabulary gap may name a field the vocabulary lacks: a proposed new field, not an error
            if gap.get('kind') != 'vocabulary' and gap.get('field') not in set(g.ALLOWED) | {None}:
                p.append(f'{i.get("function")}: gap field {gap.get("field")} not in the vocabulary')
    for x in r.get('unassigned_facts', []):
        set_by.setdefault(x.get('field'), []).append((None, x))
    for field in g.ALLOWED:
        who = set_by.get(field, [])
        if len(who) != 1:
            p.append(f'fact {field}: set {len(who)} times in the record')
            continue
        fid, x = who[0]
        if x.get('value') != facts.get(field):
            p.append(f'fact {field}: record says {x.get("value")}, program says {facts.get(field)}')
        if x.get('evidence') is None and x.get('value') not in g.ABSENCE:
            p.append(f'fact {field}: {x.get("value")} cites no evidence')
        elif x.get('evidence') is not None and x['evidence'] not in ev:
            p.append(f'fact {field}: cites unknown evidence {x["evidence"]}')
    for w in r.get('whatifs', []):
        own = {x.get('field') for x in interp.get(w.get('function'), {}).get('facts', [])}
        if w.get('field') not in own:
            p.append(f'what-if on {w.get("field")}: not a fact set by {w.get("function")}')
    return p


def check(cid, r, run_no):
    turns = [g.norm(t['text']) for t in items[cid]['dialogue'] if t['speaker'] == 'persuadee']
    persuadee = g.norm(' \n '.join(turns))
    rec = {'id': cid, 'run': run_no, 'model': MODEL, 'instructions_sha256': INSTR_SHA, 'problems': []}
    if r is None:
        rec['problems'].append('no output line')
        return rec
    rec.update({k: r.get(k, d) for k, d in (('evidence', []), ('unknown', []), ('functions', []), ('interpretation', []),
                                            ('unassigned_facts', []), ('whatifs', []), ('program', ''), ('notes', ''))})
    rec['facts'], problems = g.validate(rec['program'], persuadee)
    rec['problems'] += problems
    for w in rec['whatifs']:
        if w.get('field') not in g.ALLOWED or w.get('value') not in g.ALLOWED.get(w.get('field'), ()) or w.get('expect') not in ('donate', 'give-nothing'):
            rec['problems'].append(f'what-if not well formed: {w}')
    if len(rec['whatifs']) > 3:
        rec['problems'].append(f'{len(rec["whatifs"])} what-ifs, more than 3')
    rec['problems'] += provenance(r, turns, rec['facts'])
    res = g.run(rec['program'])
    rec['status'] = res['status']
    if res['status'] != 'ok':
        rec['problems'].append('program rejected: ' + res.get('reason', ''))
    return rec


if __name__ == '__main__':
    subsets = json.loads((HERE / 'data' / 'subsets.json').read_text())
    for prefix, ids, run_no, name in (('run1', subsets['test'], 1, 'programs-run1.jsonl'), ('run2', subsets['run2'], 2, 'programs-run2.jsonl')):
        got, bad = load(prefix)
        with ThreadPoolExecutor(12) as pool:
            recs = list(pool.map(lambda i: check(i, got.get(i), run_no), ids))
        with (HERE / 'data' / name).open('w') as f:
            for r in recs:
                f.write(json.dumps(r, ensure_ascii=False) + '\n')
        probs = [r for r in recs if r['problems']]
        print(f'{prefix}: {len(got)} output lines, {len(bad)} unreadable, {len(recs)} records, {len(probs)} with a problem,',
              f'{sum(r.get("status") == "ok" for r in recs)} programs run')
        for b in bad[:10]:
            print('   unreadable', b)
        from collections import Counter
        print('   problem kinds:', dict(Counter(re.sub(r"[:(].*", "", p) for r in probs for p in r['problems'])))
