"""Check a shared rule library for the tests in the skill decision-library-update.

    python3 lib/representation/functional-v0.5/check_library.py general-v11

Errors (exit 1):
- the runtime cannot load the library (undeclared predicate, bad arity, undeclared constant, unbound variable, a rule
  adding a non-derived fact, a cycle through (no ...));
- a rule has no (elsewhere "...") naming a decision in another domain;
- a choose rule reads a person or world predicate: a choice must come after at least one step;
- a derived predicate that no rule concludes.

Warnings:
- a person predicate that no rule reads: extraction can state it, but nothing follows from it;
- a derived predicate that is concluded but never read.

MECE report (the checklist in the skill decision-library-update, items B and C; printed, not errors):
- overlap: a rule subsumed by another (same conclusion; its conditions include all of the other's), so whenever it
  fires the other fires too;
- rename: a rule with one condition and one conclusion that only renames a fact;
- gap: a kind of case knowledge (event, state, belief, preference, habit, bias) no rule reads;
- with --fired RESULTS.jsonl: rules that fired in no chain or elimination of a run.

    python3 lib/representation/functional-v0.5/check_library.py general-v11 [--fired path/to/results.jsonl]
"""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILTIN = {'only-remaining', 'kind-of', 'option', 'all-others', 'later'}


def forms_in(text, head):
    """Every balanced (head ...) form in text."""
    out = []
    for m in re.finditer(r'\(' + re.escape(head) + r'[\s)]', text):
        depth = 0
        for j in range(m.start(), len(text)):
            depth += {'(': 1, ')': -1}.get(text[j], 0)
            if depth == 0:
                out.append(text[m.start():j + 1])
                break
    return out


def strip_comments(text):
    """Remove ; comments, but not a ; inside a string."""
    out, in_string, i = [], False, 0
    while i < len(text):
        c = text[i]
        if c == '"' and (i == 0 or text[i - 1] != '\\'):
            in_string = not in_string
        if c == ';' and not in_string:
            while i < len(text) and text[i] != '\n':
                i += 1
            continue
        out.append(c)
        i += 1
    return ''.join(out)


def atoms(section):
    """Predicate names of the atoms in a (when ...) or (then ...) body, with whether each is inside (no ...)."""
    names = []
    for m in re.finditer(r'\((no \()?([\w-]+)', section):
        if m.group(2) in ('when', 'then', 'no', 'add', 'choose'):
            continue
        names.append(m.group(2))
    return names


def main(name):
    path = HERE / 'library' / f'{name}.dsl'
    text = strip_comments(path.read_text())
    errors, warnings = [], []
    load = subprocess.run(['racket', '-e', f'(require (file "{HERE / "search.rkt"}")) (void (load-library \'{name} "{HERE}"))'],
                          capture_output=True, text=True)
    if load.returncode != 0:
        errors.append('the runtime cannot load it: ' + load.stderr.strip().splitlines()[0])
    kinds = {m.group(1): m.group(2) for m in re.finditer(r'\(predicate ([\w-]+) \d+ (\w+)', text)}
    cats = {m.group(1): m.group(2) for m in re.finditer(r'\(predicate ([\w-]+) \d+ person \(category (\w+)\)', text)}
    for p, k in kinds.items():
        if k == 'person' and p not in cats:
            errors.append(f'person predicate {p}: no (category ...)')
    read, concluded = set(), set()
    shapes = []   # (rule, conclusion predicate, set of condition predicates)
    for r in forms_in(text, 'rule'):
        rname = re.match(r'\(rule ([\w-]+)', r).group(1)
        when = forms_in(r, 'when')[0] if forms_in(r, 'when') else ''
        then = forms_in(r, 'then')[0] if forms_in(r, 'then') else ''
        elsewhere = re.search(r'\(elsewhere "([^"]+)"\)', r)
        if not elsewhere or len(elsewhere.group(1).split()) < 4:
            errors.append(f'rule {rname}: no (elsewhere "...") describing a decision in another domain')
        body = atoms(when) + re.findall(r'\(all-others \S+ ([\w-]+)\)', when)
        read.update(body)
        concluded.update(re.findall(r'\(add \(([\w-]+)', then))
        goal = (re.findall(r'\(add \(([\w-]+)', then) or ['choose'])[0]
        shapes.append((rname, goal, frozenset(x for x in body if x not in ('option',))))
        if '(choose' in then:
            direct = [p for p in body if kinds.get(p) in ('person', 'world') and p not in BUILTIN]
            if direct:
                errors.append(f'rule {rname}: a choose rule reads {", ".join(sorted(set(direct)))} directly; '
                              'it may read only derived predicates and built-ins')
    for p, k in sorted(kinds.items()):
        if k == 'derived' and p not in concluded:
            errors.append(f'derived predicate {p}: no rule concludes it')
        if k == 'derived' and p in concluded and p not in read:
            warnings.append(f'derived predicate {p}: concluded but never read')
        if k in ('person',) and p not in read:
            warnings.append(f'person predicate {p}: no rule reads it')
    # MECE report
    report = []
    for a in shapes:
        for b in shapes:
            if a is not b and a[1] == b[1] and b[2] < a[2]:
                report.append(f'overlap: {a[0]} is subsumed by {b[0]} (both conclude {a[1]}; {a[0]} adds {", ".join(sorted(a[2] - b[2]))})')
    for a in shapes:
        if len(a[2]) == 1 and a[1] != 'choose':
            report.append(f'rename: {a[0]} turns {next(iter(a[2]))} into {a[1]}')
    for c in ('event', 'state', 'belief', 'preference', 'habit', 'bias'):
        readers = [p for p, k in cats.items() if k == c and p in read]
        if not readers:
            report.append(f'gap: no rule reads any {c}')
    if '--fired' in sys.argv:
        import json
        fired = set()
        for line in open(sys.argv[sys.argv.index('--fired') + 1]):
            run = json.loads(line).get('run', {})
            for c in run.get('chains', []) + run.get('eliminations', []):
                fired |= {st['rule'] for st in c['steps']}
        for a in shapes:
            if a[0] not in fired:
                report.append(f'never fired in that run: {a[0]}')
    for line in report:
        print('mece   ', line)
    for e in errors:
        print('ERROR  ', e)
    for w in warnings:
        print('warning', w)
    print(f'{name}: {len(errors)} error(s), {len(warnings)} warning(s)')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else 'general-v11'))
