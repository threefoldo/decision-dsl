"""functional-v0.6 discovery engine (design/functional-v0.6/DESIGN.md §8–§10; Norman's architecture §11–§16).

Observations (data/<set>/observations) → programs → search with the current library → failures → discovery:
  stage 1–2  alternative existing rules and compositions: the search itself (the baseline run)
  stage 3    rule extension: an existing rule with one condition dropped, or one person condition replaced by an
             observation predicate the failed decision has
  stage 4    concept discovery: a new concept (1–2 observation patterns from the failed decision, generalised, optionally
             ordered in time) that supplies a premise an existing rule lacks; the rule reads the concept instead
Candidates are scored on all discovery decisions (explanatory gain, accuracy, reuse, complexity, redundancy), accepted
greedily under the design's minimum (gain >= 1, reuse >= 3, accuracy >= 0.5, not redundant), written to the
`discovered-v1` layer, and then measured on held-out decisions (generalisation). Rule discovery (§15) reports rule
sequences shared by the strongest chains of several decisions. No outcome is read.

    python3 discover.py baseline            # run both sets with the current library
    python3 discover.py run                 # discovery on the discovery set, then held-out evaluation
"""
import hashlib
import itertools
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
NB = HERE.parent
RUNTIME = HERE.parents[3] / 'lib/representation/functional-v0.6'
LIBDIR = RUNTIME / 'library'
OUT = HERE / 'data' / (sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else 'discovery-run-2')
KINDS = [('events', 'event'), ('states', 'state'), ('beliefs', 'belief'), ('preferences', 'preference'), ('habits', 'habit'),
         ('biases', 'bias'), ('goals', 'goal'), ('relations', 'relation'), ('actions', 'action')]
SOURCES = {   # where each group of 20 decisions lives; its programs are written to data/<name>/programs
    'discovery': {'obs': HERE / 'data/discovery/observations', 'evidence': NB / 'functional-v0.5/data/evidence',
                  'ids': NB / 'functional-v0.5/data/ids.json'},
    'heldout': {'obs': HERE / 'data/heldout/observations', 'evidence': HERE / 'data/heldout/evidence',
                'ids': HERE / 'data/heldout/ids.json'},
    'heldout-2': {'obs': HERE / 'data/heldout-2/observations', 'evidence': HERE / 'data/heldout-2/evidence',
                  'ids': HERE / 'data/heldout-2/ids.json'},
}
# --sets 2 (notebook 05 on): the first held-out decisions join discovery, and a fresh 20 are held out
SETS = ({'discovery': ['discovery', 'heldout'], 'heldout': ['heldout-2']} if '--sets' in sys.argv and sys.argv[sys.argv.index('--sets') + 1] == '2'
        else {'discovery': ['discovery'], 'heldout': ['heldout']})
TOP = 'discovered-v1'
KIND_OF = {}   # predicate -> category, filled in main
MERGES = json.loads((HERE / 'vocabulary-merges.json').read_text())['merges'] if (HERE / 'vocabulary-merges.json').exists() else {}


def canonical(atom):
    """An atom with its predicate replaced by the canonical one (vocabulary-merges.json)."""
    m = re.match(r'\(([\w-]+)', atom or '')
    return atom.replace(m.group(1), MERGES[m.group(1)], 1) if m and m.group(1) in MERGES else atom
ONLY_CONCEPTS = '--concepts-only' in sys.argv
ARITY = {}     # predicate -> (arity, kind), filled in main
BUILD_LOG = []


def well_formed(atom):
    m = re.fullmatch(r'\(([\w-]+)((?: [\w.$%-]+)*)\)', (atom or '').strip())
    return bool(m) and m.group(1) in ARITY and ARITY[m.group(1)][0] == len(m.group(2).split())
MIN_GAIN, MIN_REUSE, MIN_ACCURACY = 1, 3, 0.5


# ------------------------------------------------------------------------------------------------ data and programs

def lines(folder):
    out = {}
    for f in sorted(folder.glob('*.jsonl')):
        for l in f.open():
            if l.strip():
                r = json.loads(l)
                out[str(r['id'])] = r
    return out


def load_source(src):
    s = SOURCES[src]
    return lines(s['obs']), lines(s['evidence']), [str(i) for i in json.loads(s['ids'].read_text())['ids']]


def load(set_name):
    """A set: the union of its sources (SETS)."""
    obs, ev, ids = {}, {}, []
    for src in SETS[set_name]:
        o, e, i = load_source(src)
        obs.update(o); ev.update(e); ids += i
    return obs, ev, ids


def q(x):
    return '"' + (x or '').replace('\\', '\\\\').replace('"', "'") + '"'


def program(case, evidence, lib):
    ev = {e['id']: e for e in evidence['evidence']}
    case = merged(case)

    def tail(eid):
        e = ev.get(eid, {})
        return f'(words {q(e.get("words"))}) (evidence {eid})' + (f' (turn {e["turn"]})' if isinstance(e.get('turn'), int) else '')
    use = f'"{lib}"' if lib.startswith('/') else lib
    out = [f'(decision donation-{case["id"]}', f'  (uses {use})']
    for plural, kind in KINDS:
        items = sorted(case.get(plural) or [], key=lambda x: ev.get(x.get('evidence'), {}).get('turn') or 0)
        if not items:
            continue
        out.append(f'  ({plural}')
        for x in items:
            if not well_formed(x.get('atom', '')):
                BUILD_LOG.append(f'{case["id"]}: set aside {kind} {x.get("atom")!r}: not a known person predicate of that kind')
                continue
            hyp, alt = x.get('hypothesis'), x.get('alternative')
            if alt and not (well_formed(alt) and KIND_OF.get(alt[1:].split()[0]) == kind):
                hyp, alt = (hyp + '; ' if hyp else '') + f'other reading: {alt}', None     # free text or another kind
            if alt and not hyp:
                hyp = f'the words may instead be read as {alt}'
            if kind == 'event' and hyp and not alt:                                       # an event happened
                BUILD_LOG.append(f'{case["id"]}: event {x["atom"]} kept without its hypothesis ({hyp[:80]})')
                hyp = None
            h = f' (hypothesis {q(hyp)})' if hyp else ''
            a = f' (alternative {alt})' if alt else ''
            b = f' (because {" ".join(x["because"])})' if x.get('because') else ''
            out.append(f'    ({kind} {x["atom"]} {tail(x.get("evidence"))}{h}{a}{b})')
        out[-1] += ')'
    st = case.get('statements') or {}
    by = lambda x: f' (by {x["by"]})' if x.get('by') and x['by'] != 'person' else ''
    ls = [f'    (choice {"(one-of donate-all donate-a-little)" if c["option"] == "donate" else c["option"]}{by(c)} {tail(c.get("evidence"))})'
          for c in st.get('choice', []) if c.get('option') in ('donate-all', 'donate-a-little', 'give-nothing', 'donate')]
    def keep(x, kinds, what):
        good = well_formed(x.get('atom', '')) and ARITY[x['atom'][1:].split()[0]][1] in kinds
        if x.get('atom') and not good:
            BUILD_LOG.append(f'{case["id"]}: set aside {what} {x.get("atom")!r}: not a {"/".join(kinds)} predicate')
        return good
    choice_ev = {c.get('evidence') for c in st.get('choice', [])}
    ls += [f'    (reason (for {r["for"]}) {r["atom"]} {tail(r.get("evidence"))})' for r in st.get('reason', []) if keep(r, ('person',), 'reason') and r.get('for') in choice_ev]
    # another participant's declared choice is also an observation the search may read: they take that option
    others = [c for c in st.get('choice', []) if c.get('by') and c['by'] != 'person' and c.get('option') in ('donate-all', 'donate-a-little', 'give-nothing')]
    if others:
        out.insert(2, '  (events\n' + '\n'.join(f'    (event (takes {c["by"]} {c["option"]}) {tail(c.get("evidence"))})' for c in others) + ')')
    ls += [f'    (judgment {j["atom"]} {tail(j.get("evidence"))})' for j in st.get('judgment', []) if keep(j, ('statement',), 'judgment')]
    ls += [f'    (claim {c["atom"]}{by(c)} {tail(c.get("evidence"))})' for c in st.get('claim', []) if keep(c, ('person',), 'claim')]
    if ls:
        out.append('  (statements')
        out += ls
        out[-1] += ')'
    out[-1] += ')'
    return '\n'.join(out) + '\n'


def vocabulary():
    """Add the predicates extraction proposed (new_predicates) to observations-v1, once; same name proposed twice is
    merged, a name already declared is skipped. Returns what was added and what was skipped."""
    path = LIBDIR / 'observations-v1.dsl'
    text = path.read_text()
    have = set(re.findall(r'\(predicate ([\w-]+) ', library_text()))
    added, skipped = {}, []
    for s in SOURCES.values():
        for rec in (lines(s['obs']) if s['obs'].exists() else {}).values():
            for p in rec.get('new_predicates') or []:
                n = p.get('name')
                if not n or n in have:
                    continue
                if n in added:
                    if (added[n]['arity'], added[n]['kind']) != (p.get('arity'), p.get('kind')):
                        skipped.append(f'{n}: proposed again as {p.get("arity")}/{p.get("kind")}, kept {added[n]["arity"]}/{added[n]["kind"]}')
                    continue
                if p.get('kind') not in [k for _, k in KINDS]:
                    skipped.append(f'{n}: kind {p.get("kind")} is not an observation kind')
                    continue
                added[n] = {'arity': int(p.get('arity', 2)), 'kind': p['kind'], 'says': (p.get('says') or n).replace('"', "'"), 'case': rec['id'],
                            'args': p.get('args') if isinstance(p.get('args'), list) and len(p['args']) == int(p.get('arity', 2)) else None}
    if added:
        block = '\n  ;; proposed by extraction (functional-v0.6, 2026-10-02), accepted by the manager\n' + '\n'.join(
            f'  (predicate {n} {a["arity"]} person (category {a["kind"]})' + (f' (args {" ".join(a["args"])})' if a['args'] else '') + f' (says "{a["says"]}"))'
            for n, a in sorted(added.items()))
        text = text.rstrip()
        assert text.endswith(')')
        path.write_text(text[:-1].rstrip() + block + '\n)\n')
    return added, skipped


def merged(case):
    """The case with merged predicates, each item moved to its canonical predicate's kind."""
    if not MERGES:
        return case
    out = dict(case)
    for p, _ in KINDS:
        out[p] = []
    for p, kind in KINDS:
        for x in case.get(p) or []:
            y = dict(x, atom=canonical(x.get('atom', '')))
            if y.get('alternative'):
                y['alternative'] = canonical(y['alternative'])
            k = KIND_OF.get(y['atom'][1:].split()[0], kind)
            out[dict((kk, pp) for pp, kk in KINDS).get(k, p)].append(y)
    st = dict(case.get('statements') or {})
    for k in ('reason', 'claim'):
        st[k] = [dict(x, atom=canonical(x['atom'])) if x.get('atom') else x for x in st.get(k, [])]
    out['statements'] = st
    return out


def racket(text):
    r = subprocess.run(['racket', str(RUNTIME / 'run.rkt')], input=text, capture_output=True, text=True, cwd=RUNTIME).stdout
    return json.loads(r) if r.strip() else {'status': 'rejected', 'reason': 'no output'}


def run_set(set_name, lib, ids=None):
    obs, ev, all_ids = load(set_name)
    ids = [i for i in (ids or all_ids) if i in obs]
    with ThreadPoolExecutor(12) as pool:
        res = list(pool.map(lambda i: racket(program(obs[i], ev[i], lib)), ids))
    return dict(zip(ids, res))


def summarise(results):
    """Per decision: the stated choice, whether a chain agrees, and the rules each option's chains use."""
    out = {}
    for cid, r in results.items():
        if r.get('status') != 'ok':
            out[cid] = {'status': 'rejected', 'reason': r.get('reason', '')[:200]}
            continue
        b = r['binding_statement']
        clean = [c for c in r['chains'] if c['status'] == 'consistent' and isinstance(c.get('strength'), dict) and c['strength'].get('clean')]
        out[cid] = {'status': 'ok', 'stated': b['options'] if b and 'options' in b else (b['option'].split(' or ') if b else None),
                    'explained': r['consistent_chains'] > 0, 'explained_clean': bool(clean),
                    'strongest': [{'rules': [s['rule'] for s in c['steps']], 'strength': c.get('strength')} for c in r['chains'] if c.get('strongest')],
                    'fires': [(c['option'], c['status'], [s['rule'] for s in c['steps']]) for c in r['chains']]}
    return out


# ------------------------------------------------------------------------------------------------ the library

def form_at(text, i):
    d = 0
    for j in range(i, len(text)):
        d += {'(': 1, ')': -1}.get(text[j], 0)
        if d == 0:
            return text[i:j + 1]


def sexp(text):
    """A tiny s-expression reader: lists of symbols, strings and numbers."""
    toks = re.findall(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()]+', text)
    def parse(i):
        if toks[i] == '(':
            out, i = [], i + 1
            while toks[i] != ')':
                x, i = parse(i)
                out.append(x)
            return out, i + 1
        t = toks[i]
        return t, i + 1
    return parse(0)[0]


def show(x):
    return '(' + ' '.join(show(y) for y in x) + ')' if isinstance(x, list) else x


def library_text():
    """All layers from the observation vocabulary up to TOP, as text."""
    out, name = [], TOP
    while name:
        t = (LIBDIR / f'{name}.dsl').read_text()
        out.append(t)
        m = re.search(r'\(extends ([\w-]+)\)', t)
        name = m.group(1) if m else None
    return '\n'.join(reversed(out))


def rules_of(text):
    out = []
    for m in re.finditer(r'\(rule ([\w~-]+)', text):
        f = sexp(form_at(text, m.start()))
        when = next(x for x in f if isinstance(x, list) and x and x[0] == 'when')[1:]
        then = next(x for x in f if isinstance(x, list) and x and x[0] == 'then')[1:]
        out.append({'name': f[1], 'when': when, 'then': then, 'form': f})
    return out


def signatures(text):
    """Argument types: predicate -> tuple of sorts, from (args ...) declarations."""
    sig = {'option': ('option',), 'kind-of': ('goal', 'goal')}
    for m in re.finditer(r'\(predicate ([\w-]+) \d+ \w+(?: \(category \w+\))? \(args ([^)]*)\)', text):
        sig[m.group(1)] = tuple(m.group(2).split())
    return sig


SIG = {}


def sorts_ok(conds):
    """No variable is used as two different sorts (the runtime checks the same)."""
    seen = {}
    def note(atom):
        if isinstance(atom, list) and atom and atom[0] in SIG:
            for x, srt in zip(atom[1:], SIG[atom[0]]):
                if isinstance(x, str) and x.startswith('?'):
                    if seen.setdefault(x, srt) != srt:
                        return False
        return True
    for c in conds:
        if not isinstance(c, list):
            continue
        inner = [c[1]] if c[0] in ('no', 'at', 'count', 'sum', 'max', 'min') else ([c[1], c[2]] if c[0] in ('forall', 'conflicts') else [c])
        if not all(note(a) for a in inner):
            return False
    return True


def predicates(text):
    return {m.group(1): (int(m.group(2)), m.group(3), m.group(4))
            for m in re.finditer(r'\(predicate ([\w-]+) (\d+) (\w+)(?: \(category (\w+)\))?', text)}


def world(text):
    facts = [sexp(form_at(text, m.start()))[1] for m in re.finditer(r'\(fact \(', text)]
    opts = sexp(form_at(text, text.index('(options')))[1:]
    serves = [('serves', o[0], p[1]) for o in opts for p in o[1:] if p[0] == 'serves']
    return [o[0] for o in opts], serves, [tuple(f) for f in facts if f[0] == 'kind-of']


# ------------------------------------------------------------------------------------------------ candidates

def write_candidate(concepts, rules):
    body = '\n'.join(concepts + rules)
    h = hashlib.sha1(body.encode()).hexdigest()[:10]
    path = Path('/tmp') / f'dsl-cand-{h}.dsl'
    path.write_text(f'(library cand-{h}\n  (extends {TOP})\n{body}\n)\n')
    return str(path)


def rule_text(name, when, then, says, source):
    return (f'  (rule {name}\n    (says {q(says)})\n    (source {q(source)})\n    (elsewhere "a rule proposed by the discovery engine, to be stated for another domain on review")\n'
            f'    (when {" ".join(show(c) for c in when)})\n    (then {" ".join(show(c) for c in then)}))')


def concept_text(name, params, body, says):
    return (f'  (define-concept {name} ({" ".join(params)}) (level 2) (says {q(says)}) (source "discovery engine")\n'
            f'    {" ".join(show(c) for c in body)})')


def orphaned(rule, replaced, rules):
    """A substitution must not cut a rule off from its own exceptions: if the rule tests (no (D ...)) and every rule that
    concludes D reads the replaced predicate, D can no longer hold once the rule no longer reads it, and the exception is dead."""
    for c in rule['when']:
        if isinstance(c, list) and c[0] == 'no' and isinstance(c[1], list):
            d = c[1][0]
            producers = [r for r in rules if any(isinstance(t, list) and t[0] == 'add' and t[1][0] == d for t in r['then'])]
            if producers and all(any(isinstance(x, list) and x[0] == replaced for x in r['when']) for r in producers):
                return True
    return False


BUILTIN = {'option', 'no', 'all-others', 'only-remaining', 'at', 'before', 'after', 'during', 'equal', 'greater-than',
           'less-than', 'threshold', 'count', 'sum', 'max', 'min', 'difference', 'compare', 'conflicts'}


def reads_the_person(conds, preds):
    """A rule about a decision must read something about the person: an observation, something derived from one, or a
    concept. A rule left with world facts only (run 4: "any option serving any goal serves a want") holds for everyone."""
    concepts = set(re.findall(r'\(define-concept \(?([\w~-]+)', library_text()))
    return any(isinstance(c, list) and c[0] not in BUILTIN
               and (preds[c[0]][1] in ('person', 'derived') if c[0] in preds else c[0] in concepts)
               for c in conds)


def stage3(rules, preds, failures, stores):
    """Rule extension: drop one condition; or replace one person condition by a same-signature observation predicate."""
    cands = []
    for r in rules:
        conds = r['when']
        for i, c in enumerate(conds):
            if not isinstance(c, list) or c[0] in ('option', 'no', 'all-others', 'only-remaining') or len(conds) < 2:
                continue
            rest = conds[:i] + conds[i + 1:]
            bound = {x for cc in rest if isinstance(cc, list) for x in (cc[1:] if cc[0] != 'no' else []) if isinstance(x, str) and x.startswith('?')}
            needed = {x for t in r['then'] for x in t[1:] if isinstance(t, list) for x in ([x] if isinstance(x, str) else []) if x.startswith('?')}
            if needed <= bound and sorts_ok(rest + r['then']) and reads_the_person(rest, preds) and not (isinstance(c, list) and c[0] != 'no' and orphaned(r, c[0], rules)):
                cands.append({'stage': 3, 'kind': 'drop', 'name': f'{r["name"]}~without-{c[0]}',
                              'says': f'{r["name"]}, without the condition {show(c)}', 'when': rest, 'then': r['then'], 'base': r['name'], 'complexity': len(rest)})
            if preds.get(c[0], (0, ''))[1] == 'person':
                seen = {x['atom'].split()[0][1:] for st in stores for p, _ in KINDS for x in st.get(p) or []}
                for pname in sorted(seen):
                    if pname != c[0] and preds.get(pname, (0, ''))[0] == len(c) - 1 and preds[pname][1] == 'person' \
                            and SIG.get(pname) and SIG.get(pname) == SIG.get(c[0]) and not orphaned(r, c[0], rules) \
                            and KIND_OF.get(pname) == KIND_OF.get(c[0]):
                        # same kind as well as same argument types (Norman, 2026-10-02): a rule built on an event keeps
                        # a conclusion about that event, so a preference in its place no longer fits it (run 4c:
                        # "considering O" for "someone asks for O" kept "asked for O"; runs 2, 3a: a state for a preference)
                        nc = [pname] + c[1:]
                        cands.append({'stage': 3, 'kind': 'alternative', 'name': f'{r["name"]}~via-{pname}',
                                      'says': f'{r["name"]}, with {show(nc)} in place of {show(c)}', 'when': conds[:i] + [nc] + conds[i + 1:],
                                      'then': r['then'], 'base': r['name'], 'complexity': len(conds)})
    return cands


def atoms_of(case):
    """The decision's observation atoms with their turns: items of every kind, reasons, claims and judgments."""
    case = merged(case)
    out = []
    for p, _ in KINDS:
        for x in case.get(p) or []:
            out.append((tuple(sexp(x['atom'])), x.get('evidence')))
    st = case.get('statements') or {}
    for k in ('reason', 'claim', 'judgment'):
        for x in st.get(k, []):
            if x.get('atom'):
                out.append((tuple(sexp(x['atom'])), x.get('evidence')))
    return out


KEEP = {'person', 'persuader'}


def generalise_body(atoms, options, goals):
    """Generalise a set of observation atoms jointly: an option becomes ?o, the first goal ?k (linked to ?o through
    serves and kind-of), every other constant a variable shared wherever the same constant recurs."""
    names, out, link = {}, [], False
    for atom in atoms:
        g = [atom[0]]
        sig = SIG.get(atom[0], ())
        for pos, a in enumerate(atom[1:]):
            srt = sig[pos] if pos < len(sig) else 'topic'
            if a in KEEP:
                g.append(a)
            elif a in options and srt == 'option':
                g.append('?o')
            elif a in goals and srt == 'goal' and (not link or names.get((a, srt)) == '?k'):
                names.setdefault((a, srt), '?k')
                link = True
                g.append(names[(a, srt)])
            else:
                names.setdefault((a, srt), f'?x{len(names) + 1}')     # the same constant in another sort is another variable
                g.append(names[(a, srt)])
        out.append(g)
    linked = any('?o' in g or '?k' in g for g in out)
    return out, link, linked


def stage4(rules, preds, failures, stores, evidence, options, serves, kindof, max_size=3):
    """Concepts that supply a derived premise (?o) of a rule, from 1..max_size observation atoms of a failed decision,
    generalised jointly, at least one linked to the option; with a time-order variant when the turns differ."""
    goals = {s[2] for s in serves} | {k[1] for k in kindof} | {k[2] for k in kindof}
    targets = [(r, i, c) for r in rules for i, c in enumerate(r['when'])
               if isinstance(c, list) and preds.get(c[0], (0, ''))[1] == 'derived' and c[1:] == ['?o']]
    bodies, seen = [], set()
    for cid in failures:
        turn = {e['id']: e.get('turn') for e in evidence[cid]['evidence']}
        atoms = list({a: (a, turn.get(e) or 0) for a, e in atoms_of(stores[cid])}.values())
        for n in range(1, max_size + 1):
            for combo in itertools.combinations(atoms, n):
                gen, link, linked = generalise_body([a for a, _ in combo], options, goals)
                if not linked:
                    continue
                conds = [['option', '?o']] + ([['serves', '?o', '?g'], ['kind-of', '?g', '?k']] if link else []) + gen
                variants = [conds]
                turns = [t for _, t in combo]
                if n > 1 and all(turns) and len(set(turns)) == n:
                    order = sorted(range(n), key=lambda k: turns[k])
                    timed = [['at', gen[k], f'?t{k}'] for k in range(n)] + [['before', f'?t{a}', f'?t{b}'] for a, b in zip(order, order[1:])]
                    variants.append(conds[:len(conds) - n] + timed)
                for v in variants:
                    key = show(['and'] + v)
                    if key not in seen and sorts_ok(v):
                        seen.add(key)
                        bodies.append(v)
    return bodies, targets


def match_body(body, store_atoms, turns, options, serves, kindof):
    """Does the concept body hold in a decision for some option? (Python check, before the runtime)"""
    facts = list(store_atoms)
    def unify(p, f, b):
        if len(p) != len(f) or p[0] != f[0]:
            return None
        b = dict(b)
        for x, y in zip(p[1:], f[1:]):
            if isinstance(x, str) and x.startswith('?'):
                if x in b and b[x] != y:
                    return None
                b[x] = y
            elif x != y:
                return None
        return b
    world = [('option', o) for o in options] + list(serves) + list(kindof)
    def solve(conds, b):
        if not conds:
            yield b
            return
        c, rest = conds[0], conds[1:]
        if c[0] == 'before':
            if b.get(c[1], 0) and b.get(c[2], 0) and b[c[1]] < b[c[2]]:
                yield from solve(rest, b)
            return
        if c[0] == 'at':
            for f in facts:
                b2 = unify(tuple(c[1]), f, b)
                if b2 is not None:
                    b3 = unify(('t', c[2]), ('t', turns.get(f, 0)), b2)
                    if b3 is not None:
                        yield from solve(rest, b3)
            return
        if c[0] == 'kind-of':
            g = b.get(c[1])
            if g is not None and (c[2] not in b or b[c[2]] == g):
                yield from solve(rest, dict(b, **{c[2]: g}))
        pool = world if c[0] in ('option', 'serves', 'kind-of') else facts
        for f in pool:
            b2 = unify(tuple(c), f, b)
            if b2 is not None:
                yield from solve(rest, b2)
    return next(solve(body, {}), None) is not None


# ------------------------------------------------------------------------------------------------ scoring

def firing(res, name, ids):
    right = wrong = reuse = 0
    for c in ids:
        r = res.get(c, {})
        if r.get('status') != 'ok':
            continue
        fired = [f for f in r['fires'] if name in f[2]]
        reuse += bool(fired)
        if r['stated']:
            right += sum(1 for f in fired if f[1] == 'consistent')
            wrong += sum(1 for f in fired if f[1] != 'consistent')
    return right, wrong, reuse


def score(cand, base_sum, propose, validate):
    """Gain = failures in the propose fold now explained by a clean chain; accuracy and reuse on the propose fold;
    generalisation = how its chains fare on the validate fold, which played no part in proposing it."""
    concepts = [concept_text(cand['concept'], ['?o'], cand['body'], 'discovered: ' + show(['and'] + cand['body']))] if cand['kind'] == 'concept' else []
    lib = write_candidate(concepts, [rule_text(cand['name'], cand['when'], cand['then'], cand['says'], 'discovery engine')])
    res = summarise(run_set('discovery', lib))
    rejected = [c for c, r in res.items() if r['status'] != 'ok']
    if rejected:
        return dict(cand, rejected=res[rejected[0]].get('reason'))
    gain = sum(1 for c in propose if res[c].get('stated') and res[c]['explained_clean'] and not base_sum[c].get('explained_clean'))
    lost = sum(1 for c in propose + validate if base_sum[c].get('explained_clean') and not res[c].get('explained_clean'))
    right, wrong, reuse = firing(res, cand['name'], propose)
    vr, vw, vreuse = firing(res, cand['name'], validate)
    return dict(cand, gain=gain, lost=lost, reuse=reuse, accuracy=round(right / (right + wrong), 2) if right + wrong else 0.0,
                validation={'fires in': vreuse, 'agree': vr, 'contradict': vw}, lib=lib)


def accept_into_library(c):
    t = (LIBDIR / f'{TOP}.dsl').read_text().rstrip()
    assert t.endswith(')')
    add = f'\n  ;; accepted {c["name"]}: stage {c["stage"]} ({c["kind"]}); gain {c["gain"]}, reuse {c["reuse"]}, accuracy {c["accuracy"]}, complexity {c["complexity"]}\n'
    if c['kind'] == 'concept':
        add += concept_text(c['concept'], ['?o'], c['body'], 'discovered: ' + show(['and'] + c['body'])) + '\n'
    add += rule_text(c['name'], c['when'], c['then'], c['says'], 'discovery engine (accepted)') + '\n'
    (LIBDIR / f'{TOP}.dsl').write_text(t[:-1] + add + ')\n')


def rule_sequences(summary):
    """§15: pairs of consecutive rules shared by the strongest chains of several decisions."""
    seen = defaultdict(set)
    for cid, r in summary.items():
        for s in r.get('strongest', []):
            for a, b in zip(s['rules'], s['rules'][1:]):
                seen[(a, b)].add(cid)
    return sorted(([a, b, sorted(c)] for (a, b), c in seen.items() if len(c) >= 3), key=lambda x: -len(x[2]))


def main(cmd):
    OUT.mkdir(parents=True, exist_ok=True)
    _t = library_text(); _p = predicates(_t)
    KIND_OF.update({k: v[2] for k, v in _p.items() if v[2]}); ARITY.update({k: (v[0], v[1]) for k, v in _p.items()})
    if cmd == 'programs':
        for name in SOURCES:
            if not SOURCES[name]['obs'].exists():
                continue
            obs, ev, ids = load_source(name)
            d = HERE / 'data' / name / 'programs'
            d.mkdir(parents=True, exist_ok=True)
            for i in ids:
                if i in obs:
                    (d / f'{i}.dsl').write_text(program(obs[i], ev[i], TOP))
        print('programs written'); return
    if cmd == 'vocabulary':
        added, skipped = vocabulary()
        print(len(added), 'predicates added:', ', '.join(sorted(added)))
        print('skipped:', skipped)
        return
    text = library_text()
    rules, preds = rules_of(text), predicates(text)
    KIND_OF.update({k: v[2] for k, v in preds.items() if v[2]})
    ARITY.update({k: (v[0], v[1]) for k, v in preds.items()})
    SIG.update(signatures(text))
    options, serves, kindof = world(text)
    base = {s: summarise(run_set(s, TOP)) for s in SETS}
    (OUT / 'baseline.json').write_text(json.dumps(base, indent=1) + '\n')
    (OUT / 'build-log.txt').write_text('\n'.join(sorted(set(BUILD_LOG))) + '\n')
    print(len(set(BUILD_LOG)), 'build corrections (data/discovery-run/build-log.txt)')
    for s, r in base.items():
        st = [c for c, x in r.items() if x.get('stated')]
        print(s, 'decisions', len(r), '| with a stated choice', len(st), '| explained', sum(r[c]['explained'] for c in st),
              '| rejected', [c for c, x in r.items() if x['status'] != 'ok'])
    if cmd == 'baseline':
        return
    obs, ev, ids = load('discovery')
    import random
    order = sorted(i for i in ids if i in obs)
    random.Random(20261003).shuffle(order)
    n_val = round(len(order) * 0.3)   # 6 of 20 (notebooks 02-03), 12 of 40
    validate, propose = sorted(order[:n_val], key=int), sorted(order[n_val:], key=int)
    print('propose fold', propose, '| validate fold', validate)
    log, accepted = [], []
    for rnd in range(5):
        cur = summarise(run_set('discovery', TOP))
        # a failure: a stated choice that no clean chain reaches (no event after the choice, not the choice's own words)
        failures = [c for c in propose if cur[c].get('stated') and not cur[c]['explained_clean']]
        print(f'round {rnd}: failures {failures}')
        if not failures:
            break
        fstores = [obs[c] for c in failures]
        c3 = stage3(rules_of(library_text()), preds, failures, fstores)
        bodies, targets = stage4(rules_of(library_text()), preds, failures, obs, ev, options, serves, kindof)
        stores = {}
        for cid in ids:
            if cid in obs:
                tn = {e['id']: e.get('turn') or 0 for e in ev[cid]['evidence']}
                at = atoms_of(obs[cid])
                stores[cid] = ([a for a, _ in at], {a: tn.get(e, 0) for a, e in at})
        with ThreadPoolExecutor(12) as pool:
            reach = list(pool.map(lambda v: sum(match_body(v, st[0], st[1], options, serves, kindof) for st in stores.values()), bodies))
        kept = [v for v, n in zip(bodies, reach) if n >= MIN_REUSE]
        c4 = []
        for v in kept:
            name = 'c-' + hashlib.sha1(show(['and'] + v).encode()).hexdigest()[:6]
            for r, i, c in targets:
                if not sorts_ok(r['when'][:i] + r['when'][i + 1:]):
                    continue
                c4.append({'stage': 4, 'kind': 'concept', 'concept': name, 'body': v, 'name': f'{r["name"]}~via-{name}',
                           'says': f'{r["name"]}, with the concept {name} in place of {show(c)}',
                           'when': r['when'][:i] + [[name, '?o']] + r['when'][i + 1:], 'then': r['then'], 'base': r['name'],
                           'complexity': len(v) + len(r['when'])})
        if ONLY_CONCEPTS:
            c3 = []
        print(f'  stage 3 candidates {len(c3)}; concept bodies {len(bodies)}, holding in >= {MIN_REUSE} decisions {len(kept)}; stage 4 candidates {len(c4)}')
        # quick screen: does the candidate repair at least one failure?
        def repairs(c):
            concepts = [concept_text(c['concept'], ['?o'], c['body'], 'x')] if c['kind'] == 'concept' else []
            lib = write_candidate(concepts, [rule_text(c['name'], c['when'], c['then'], c['says'], 'x')])
            res = summarise({f: racket(program(obs[f], ev[f], lib)) for f in failures})
            return any(r.get('explained_clean') for r in res.values())
        with ThreadPoolExecutor(12) as pool:
            ok = [c for c, good in zip(c3 + c4, pool.map(repairs, c3 + c4)) if good]
        print(f'  repair at least one failure: {len(ok)}')
        with ThreadPoolExecutor(3) as pool:
            scored = list(pool.map(lambda c: score(c, cur, propose, validate), ok))
        scored = [c for c in scored if 'gain' in c]
        for c in scored:
            log.append(dict({k: v for k, v in c.items() if k != 'lib'}, round=rnd))
        # acceptance: the design's minimum on the propose fold, nothing lost, and generalisation on the validate fold:
        # it fires there and its chains agree with the statements at least as often as they contradict them
        good = [c for c in scored if c['gain'] >= MIN_GAIN and c['reuse'] >= MIN_REUSE and c['accuracy'] >= MIN_ACCURACY
                and c['lost'] == 0 and c['validation']['fires in'] >= 1 and c['validation']['agree'] >= c['validation']['contradict']]
        if not good:
            break
        # stage order first (cheaper theory change), then gain, accuracy, reuse, simplicity
        best = sorted(good, key=lambda c: (c['stage'], -c['gain'], -c['accuracy'], -c['reuse'], c['complexity']))[0]
        accept_into_library(best)
        accepted.append({k: v for k, v in best.items() if k != 'lib'})
        print(f'  accepted {best["name"]}: gain {best["gain"]} reuse {best["reuse"]} accuracy {best["accuracy"]}')
    with (OUT / 'candidates.jsonl').open('w') as f:
        for c in log:
            f.write(json.dumps(c, ensure_ascii=False) + '\n')
    final = {s: summarise(run_set(s, TOP)) for s in SETS}
    (OUT / 'final.json').write_text(json.dumps(final, indent=1) + '\n')
    report = {'accepted': accepted, 'rule_sequences': rule_sequences(final['discovery']), 'folds': {'propose': propose, 'validate': validate}}
    for s in SETS:
        st = [c for c, x in final[s].items() if x.get('stated')]
        report[s] = {'with a stated choice': len(st),
                     'explained before': sum(base[s][c]['explained'] for c in st if base[s][c]['status'] == 'ok'),
                     'explained after': sum(final[s][c]['explained'] for c in st),
                     'explained by a clean chain before': sum(base[s][c].get('explained_clean', False) for c in st if base[s][c]['status'] == 'ok'),
                     'explained by a clean chain after': sum(final[s][c]['explained_clean'] for c in st)}
    # held-out accuracy of the accepted rules
    ho = final['heldout']
    for a in accepted:
        fired = [(c, f[1]) for c, r in ho.items() if r['status'] == 'ok' and r['stated'] for f in r['fires'] if a['name'] in f[2]]
        a['heldout'] = {'fires in': len({c for c, _ in fired}), 'consistent': sum(1 for _, s in fired if s == 'consistent'),
                        'contradicts': sum(1 for _, s in fired if s != 'consistent')}
    report['accepted'] = accepted
    (OUT / 'report.json').write_text(json.dumps(report, indent=1) + '\n')
    print(json.dumps(report, indent=1))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'baseline')
