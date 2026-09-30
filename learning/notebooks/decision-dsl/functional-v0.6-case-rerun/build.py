"""functional-v0.6: step 4 redone by agent decision-case-knowledge (CASE.md) on the agents pilot's evidence and
functions (functional-v0.4-agents-pilot-02), then assembled, checked and run. No outcome is read.

    python3 instructions.py        # CASE.md from the v0.6 library layers
    python3 build.py               # data/programs/<id>.dsl, data/results.jsonl, data/checks.json

Checks per record (each a list of problems):
- every item's predicate is a person predicate of the list's kind, with the right arity;
- every item and statement cites an evidence item that exists; every because-cause is an item of the record;
- every evidence item is used (by an item, a statement or a gap) or set aside with a reason.
"""
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent / 'functional-v0.4-agents-pilot-02'
RUNTIME = HERE.parents[3] / 'lib/representation/functional-v0.6'
KINDS = [('events', 'event'), ('states', 'state'), ('beliefs', 'belief'), ('preferences', 'preference'), ('habits', 'habit'), ('biases', 'bias')]
LIB = 'pfg-donation-v5'


def lines(folder):
    out = {}
    for f in sorted(folder.glob('*.jsonl')):
        for l in f.open():
            if l.strip():
                r = json.loads(l)
                out[str(r['id'])] = r
    return out


def predicates(name):
    text = (RUNTIME / 'library' / f'{name}.dsl').read_text()
    m = re.search(r'\(extends ([\w-]+)\)', text)
    out = predicates(m.group(1)) if m else {}
    for p in re.finditer(r'\(predicate ([\w-]+) (\d+) (\w+)(?: \(category (\w+)\))?', text):
        out[p.group(1)] = (int(p.group(2)), p.group(3), p.group(4))
    return out


def check(case, evidence, preds):
    problems, ev = [], {e['id'] for e in evidence['evidence']}
    atoms = set()
    for plural, kind in KINDS:
        for x in case.get(plural) or []:
            m = re.fullmatch(r'\((\S+)((?: [\w.-]+)*)\)', x.get('atom', ''))
            d = preds.get(m.group(1)) if m else None
            if not d or d[1] != 'person' or d[0] != len(m.group(2).split()) or d[2] != kind:
                problems.append(f'{kind} {x.get("atom")}: not a {kind} predicate with that arity')
            if x.get('evidence') not in ev:
                problems.append(f'{kind} {x.get("atom")}: evidence {x.get("evidence")} unknown')
            atoms.add(x.get('atom'))
    for plural, kind in KINDS:
        for x in case.get(plural) or []:
            for b in x.get('because') or []:
                if b not in atoms:
                    problems.append(f'{x["atom"]} because {b}: the cause is not an item')
    st = case.get('statements') or {}
    used = {x.get('evidence') for p, _ in KINDS for x in case.get(p) or []}
    used |= {s.get('evidence') for k in ('choice', 'approval') for s in st.get(k, [])}
    used |= {e for g in case.get('gaps', []) for e in (g.get('evidence') or [])} | {s.get('evidence') for s in case.get('set_aside', [])}
    # a gap covers the evidence of its function
    return problems, sorted(ev - used - {None}, key=lambda e: int(e[1:]) if e[1:].isdigit() else 0)


def q(s):
    return '"' + (s or '').replace('\\', '\\\\').replace('"', "'") + '"'


def program(case, evidence):
    ev = {e['id']: e for e in evidence['evidence']}
    def tail(eid):
        e = ev.get(eid, {})
        turn = f' (turn {e["turn"]})' if isinstance(e.get('turn'), int) else ''
        return f'(words {q(e.get("words"))}) (evidence {eid}){turn}'
    out = [f'(decision donation-{case["id"]}', f'  (uses {LIB})']
    for plural, kind in KINDS:
        items = sorted(case.get(plural) or [], key=lambda x: ev.get(x['evidence'], {}).get('turn') or 0)
        if not items:
            continue
        out.append(f'  ({plural}')
        for x in items:
            h = f' (hypothesis {q(x["hypothesis"])})' if x.get('hypothesis') else ''
            a = f' (alternative {x["alternative"]})' if x.get('hypothesis') and x.get('alternative') else ''
            b = f' (because {" ".join(x["because"])})' if x.get('because') else ''
            out.append(f'    ({kind} {x["atom"]} {tail(x["evidence"])}{h}{a}{b})')
        out[-1] += ')'
    st = case.get('statements') or {}
    ls = [f'    (choice {"(one-of donate-all donate-a-little)" if c["option"] == "donate" else c["option"]} {tail(c["evidence"])})' for c in st.get('choice', [])] \
        + [f'    (approval {a["atom"]} {tail(a["evidence"])})' for a in st.get('approval', [])]
    if ls:
        out.append('  (statements')
        out += ls
        out[-1] += ')'
    out[-1] += ')'
    return '\n'.join(out) + '\n'


def main():
    case, evidence, fns = lines(HERE / 'data' / 'case'), lines(PILOT / 'data' / 'evidence'), lines(PILOT / 'data' / 'functions')
    preds = predicates(LIB)
    ids = json.loads((PILOT / 'data' / 'ids.json').read_text())['ids']
    (HERE / 'data' / 'programs').mkdir(parents=True, exist_ok=True)
    checks = {}
    with (HERE / 'data' / 'results.jsonl').open('w') as f:
        for cid in ids:
            c = case[cid]
            # evidence covered through a gap's function
            fev = {fn['id']: fn['evidence'] for fn in fns[cid]['functions']}
            for g in c.get('gaps', []):
                g['evidence'] = fev.get(g.get('function'), [])
            problems, unused = check(c, evidence[cid], preds)
            checks[cid] = {'problems': problems, 'evidence not used or set aside': unused}
            text = program(c, evidence[cid])
            (HERE / 'data' / 'programs' / f'{cid}.dsl').write_text(text)
            r = subprocess.run(['racket', str(RUNTIME / 'run.rkt')], input=text, capture_output=True, text=True, cwd=RUNTIME).stdout
            r = json.loads(r) if r.strip() else {'status': 'rejected', 'reason': 'no output'}
            if r['status'] != 'ok':
                problems.append('rejected: ' + r['reason'][:200])
            f.write(json.dumps({'id': cid, 'run': r}, ensure_ascii=False) + '\n')
    (HERE / 'data' / 'checks.json').write_text(json.dumps(checks, indent=1) + '\n')
    for cid, c in checks.items():
        if c['problems'] or c['evidence not used or set aside']:
            print(cid, c['problems'][:3], 'unused:', c['evidence not used or set aside'])
    print('records with a problem:', sum(bool(c['problems']) for c in checks.values()), '; with unused evidence:', sum(bool(c['evidence not used or set aside']) for c in checks.values()))


if __name__ == '__main__':
    main()
