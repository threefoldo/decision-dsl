"""functional-v0.5: step 4 redone by agent decision-case-knowledge (CASE.md) on the agents pilot's evidence and
functions (functional-v0.4-agents-pilot-02), then assembled, checked and run. No outcome is read.

    python3 instructions.py        # CASE.md from the library layers
    python3 build.py [CASE OUT]    # case records in data/CASE (default case) -> data/OUT/ (default: data/)
                                   # notebook 02 used data/case -> data/; notebook 03 uses data/case-new -> data/run-03/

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
PILOT = HERE
RUNTIME = HERE.parents[3] / 'lib/representation/functional-v0.5'
KINDS = [('events', 'event'), ('states', 'state'), ('beliefs', 'belief'), ('preferences', 'preference'), ('habits', 'habit'), ('biases', 'bias')]
LIB = 'pfg-donation-v4'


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


def usable():
    """Predicates the search can use: read by some rule's conditions, or named by a conflicts declaration."""
    names, text = set(), ''
    name = LIB
    while name:
        t = (RUNTIME / 'library' / f'{name}.dsl').read_text()
        text += t
        m = re.search(r'\(extends ([\w-]+)\)', t)
        name = m.group(1) if m else None
    for m in re.finditer(r'\(when (.*?)\)\s*\(then', text, re.S):
        names |= set(re.findall(r'\((?:no \()?([\w-]+)', m.group(1))) | set(re.findall(r'\(all-others \S+ ([\w-]+)\)', m.group(1)))
    for m in re.finditer(r'\(conflicts \(([\w-]+)[^)]*\) \(([\w-]+)', text):
        names |= {m.group(1), m.group(2)}
    return names


def unusable(case):
    """Items in the program that no rule reads and no constraint uses (Norman, 2026-09-30)."""
    ok, out = usable(), []
    causes = {b for p, _ in KINDS for x in case.get(p) or [] for b in x.get('because') or []}
    for plural, kind in KINDS:
        for x in case.get(plural) or []:
            if x['atom'].split()[0][1:] not in ok and x['atom'] not in causes:   # a stated cause of an item is usable
                out.append(f'{kind} {x["atom"]}')
    st = case.get('statements') or {}
    for j in st.get('judgment', []):
        if j['atom'].split()[0][1:] not in ok:
            out.append(f'judgment {j["atom"]}')
    for k in ('reason', 'claim'):
        for x in st.get(k, []):
            if not x.get('atom'):
                out.append(f'{k} (text) "{x.get("says")}"')
            elif x['atom'].split()[0][1:] not in ok:
                out.append(f'{k} {x["atom"]}')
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
    atoms |= {x.get('atom') for k in ('reason', 'claim') for x in (case.get('statements') or {}).get(k, [])}   # also items
    for plural, kind in KINDS:
        for x in case.get(plural) or []:
            for b in x.get('because') or []:
                if b not in atoms:
                    problems.append(f'{x["atom"]} because {b}: the cause is not an item')
    st = case.get('statements') or {}
    used = {x.get('evidence') for p, _ in KINDS for x in case.get(p) or []}
    used |= {s.get('evidence') for k in ('choice', 'reason', 'judgment', 'claim') for s in st.get(k, [])}
    choice_ev = {c.get('evidence') for c in st.get('choice', [])}
    for r in st.get('reason', []):
        if r.get('for') not in choice_ev:
            problems.append(f'reason {r.get("says")}: for {r.get("for")} is not the evidence of a choice')
    for k in ('choice', 'reason', 'judgment', 'claim'):
        for x in st.get(k, []):
            if x.get('evidence') not in ev:
                problems.append(f'{k} {x}: evidence unknown')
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
            # an alternative reading is kept even when the agent gave no hypothesis text; the runtime needs one
            hyp = x.get('hypothesis') or (f'the words may instead be read as {x["alternative"]}' if x.get('alternative') else None)
            h = f' (hypothesis {q(hyp)})' if hyp else ''
            a = f' (alternative {x["alternative"]})' if hyp and x.get('alternative') else ''
            b = f' (because {" ".join(x["because"])})' if x.get('because') else ''
            out.append(f'    ({kind} {x["atom"]} {tail(x["evidence"])}{h}{a}{b})')
        out[-1] += ')'
    st = case.get('statements') or {}
    by = lambda x: f' (by {x["by"]})' if x.get('by') and x['by'] != 'person' else ''
    ls = [f'    (choice {"(one-of donate-all donate-a-little)" if c["option"] == "donate" else c["option"]}{by(c)} {tail(c["evidence"])})' for c in st.get('choice', [])] \
        + [f'    (reason (for {r["for"]}) {r["atom"]} {tail(r["evidence"])})' for r in st.get('reason', []) if r.get('atom')] \
        + [f'    (judgment {j["atom"]} {tail(j["evidence"])})' for j in st.get('judgment', [])] \
        + [f'    (claim {c["atom"]}{by(c)} {tail(c["evidence"])})' for c in st.get('claim', []) if c.get('atom')]
    if ls:
        out.append('  (statements')
        out += ls
        out[-1] += ')'
    out[-1] += ')'
    return '\n'.join(out) + '\n'


def main(case_dir='case', out_dir=''):
    OUT = HERE / 'data' / out_dir if out_dir else HERE / 'data'
    OUT.mkdir(parents=True, exist_ok=True)
    case, evidence, fns = lines(HERE / 'data' / case_dir), lines(PILOT / 'data' / 'evidence'), lines(PILOT / 'data' / 'functions')
    preds = predicates(LIB)
    ids = json.loads((PILOT / 'data' / 'ids.json').read_text())['ids']
    (OUT / 'programs').mkdir(parents=True, exist_ok=True)
    checks = {}
    with (OUT / 'results.jsonl').open('w') as f:
        for cid in ids:
            c = case[cid]
            # evidence covered through a gap's function
            fev = {fn['id']: fn['evidence'] for fn in fns[cid]['functions']}
            for g in c.get('gaps', []):
                g['evidence'] = fev.get(g.get('function'), [])
            problems, unused = check(c, evidence[cid], preds)
            checks[cid] = {'problems': problems, 'evidence not used or set aside': unused, 'items nothing can use': unusable(c)}
            text = program(c, evidence[cid])
            (OUT / 'programs' / f'{cid}.dsl').write_text(text)
            r = subprocess.run(['racket', str(RUNTIME / 'run.rkt')], input=text, capture_output=True, text=True, cwd=RUNTIME).stdout
            r = json.loads(r) if r.strip() else {'status': 'rejected', 'reason': 'no output'}
            if r['status'] != 'ok':
                problems.append('rejected: ' + r['reason'][:200])
            f.write(json.dumps({'id': cid, 'run': r}, ensure_ascii=False) + '\n')
    (OUT / 'checks.json').write_text(json.dumps(checks, indent=1) + '\n')
    # the strongest chains for each binding choice (runtime: through a stated reason; clean; fewest open readings;
    # most corroboration)
    rows = []
    for l in (OUT / 'results.jsonl').open():
        x = json.loads(l)
        r = x['run']
        if r.get('status') != 'ok' or not r['binding_statement']:
            rows.append({'id': x['id'], 'choice': None, 'by': 'no choice stated'})
            continue
        best = [c for c in r['chains'] if c.get('strongest')]
        if not best:
            by = 'no chain agrees'
        else:
            st = best[0]['strength']
            by = ('through their stated reason' if st['through_reason'] else 'a chain') + ('' if st['clean'] else ', resting on the choice\'s words or a later event') \
                 + (f', {st["open_readings"]} open reading(s)' if st['open_readings'] else '')
        rows.append({'id': x['id'], 'choice': r['binding_statement']['option'], 'by': by,
                     'reasons': [s['atom'] for s in r['stated_reasons']],
                     'strongest': [{'chain': ' > '.join(s['rule'] for s in c['steps']), 'strength': c['strength'],
                                    'facts': [f['fact'] + '@' + str(f['turn']) for f in c['facts'] if f['kind'] == 'person']} for c in best]})
    (OUT / 'explained.json').write_text(json.dumps(rows, indent=1, ensure_ascii=False) + '\n')
    from collections import Counter
    print(dict(Counter(r['by'] for r in rows)))
    for cid, c in checks.items():
        if c['problems'] or c['evidence not used or set aside']:
            print(cid, c['problems'][:3], 'unused:', c['evidence not used or set aside'])
    print('records with a problem:', sum(bool(c['problems']) for c in checks.values()), '; with unused evidence:', sum(bool(c['evidence not used or set aside']) for c in checks.values()))
    from collections import Counter
    un = Counter(x.split(' ', 1)[0] + ' ' + (x.split()[1].strip('(') if not x.split(' ', 1)[0] in ('reason', 'claim') else '(text)') for c in checks.values() for x in c['items nothing can use'])
    print('items nothing can use:', sum(un.values()), dict(un.most_common()))


if __name__ == '__main__':
    import sys
    main(*sys.argv[1:3])
