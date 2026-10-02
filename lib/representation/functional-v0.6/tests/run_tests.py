"""Conformance tests for functional-v0.6 (v0.5 tests, plus concepts and the primitive vocabulary) (design/functional-v0.1/NOTE.md §4).

    python3 lib/representation/functional-v0.6/tests/run_tests.py

Each case writes a small library and program to a temporary directory, runs run.rkt, and checks one property of the
semantics. The v0.4 defects Codex's review found (a known false read as unknown, a bare symbol read as true, an
unselected rule executed) have their own cases here.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

RUN = Path(__file__).resolve().parents[1] / 'run.rkt'

LIB = '''(library test-lib
  (constants a b o1 o2)
  (predicate p 1 person (category preference) (says "?1 has p"))
  (predicate q 1 person (category belief) (says "?1 has q"))
  (predicate w 1 world (says "?1 has w"))
  (predicate d 1 derived (says "?1 has d"))
  (predicate e 1 derived (says "?1 has e"))
  (predicate ruled-out 1 derived (says "option ?1 is ruled out"))
  (predicate ev 1 person (category event) (says "?1 happened"))
  (predicate ok 1 statement (says "the person approves of ?1"))
  (predicate serves 2 world (says "?1 serves goal ?2"))
  (predicate has-property 2 world (says "?1 has property ?2"))
  (predicate amt 2 person (category state) (says "?1 is amount ?2"))
  (predicate gl 1 person (category goal) (says "the person aims at ?1"))
  (conflicts (ok ?x) (p ?x))
  %s)'''


def rule(name, when, then):
    return f'(rule {name} (says "{name}") (source "test") (when {when}) (then {then}))'


KIND = {'p': 'preference', 'q': 'belief', 'ev': 'event', 'd': 'preference', 'ok': 'preference', 'amt': 'state', 'gl': 'goal'}
SECTION = {'event': 'events', 'state': 'states', 'belief': 'beliefs', 'preference': 'preferences', 'habit': 'habits', 'bias': 'biases', 'goal': 'goals', 'relation': 'relations', 'action': 'actions'}


def forms(text):
    """Top-level (...) forms of a string."""
    out, depth, start, instr = [], 0, None, False
    for i, ch in enumerate(text):
        if ch == '"' and (i == 0 or text[i - 1] != '\\'):
            instr = not instr
        if instr:
            continue
        if ch == '(':
            if depth == 0:
                start = i
            depth += 1
        elif ch == ')':
            depth -= 1
            if depth == 0:
                out.append(text[start:i + 1])
    return out


def program(items='', options='(o1) (o2)', extra=''):
    """v0.5: items of each kind go in that kind's section; (world ...) forms pass through."""
    groups = {}
    for f in forms(items):
        head = f[1:].split()[0]
        groups.setdefault(SECTION.get(head, head), []).append(f)
    body = ' '.join(f if k == 'world' else f'({k} {" ".join(fs)})' for k, fs in groups.items() for f in ([' '.join(fs)] if k != 'world' else fs))
    return f'(decision t (uses "LIB") (asks "?") (options {options}) {body} {extra})'


def kind_of(atom):
    m = re.match(r'\((?:not \()?([\w-]+)', atom)
    return KIND[m.group(1)]


def fact(atom, words='"w"'):
    return f'({kind_of(atom)} {atom} (words {words}) (evidence E1))'


def run(lib_rules, prog):
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / 'lib.dsl').write_text(LIB % lib_rules)
        out = subprocess.run(['racket', str(RUN)], input=prog.replace('"LIB"', '"lib.dsl"'), capture_output=True,
                             text=True, cwd=d).stdout
    return json.loads(out)


def rules_of(r, option):
    return [[s['rule'] for s in c['steps']] for c in r['chains'] if c['option'] == option]


CASES = []


def case(name):
    def wrap(f):
        CASES.append((name, f))
        return f
    return wrap


@case('01 a chain of two rules: a fact, an intermediate conclusion, a choice')
def _():
    r = run(rule('r1', '(p ?x)', '(add (d ?x))') + rule('r2', '(d a)', '(choose o1)'), program(fact('(p a)')))
    return rules_of(r, 'o1') == [['r1', 'r2']]


@case('02 open world: a missing person fact blocks the rule and names what is needed')
def _():
    r = run(rule('r', '(q person)', '(choose o2)'), program())
    return r['chains'] == [] and r['blocked_rules'] == [{'rule': 'r', 'action': 'choose', 'needs': ['(q person)']}]


@case('03 a person fact stated false is not unknown (v0.4 lost known false)')
def _():
    lib = rule('r', '(no (q person))', '(choose o2)')
    unknown = run(lib, program())
    false = run(lib, program('(belief (not (q person)) (words "never") (evidence E1))'))
    return unknown['chains'] == [] and unknown['blocked_rules'] and rules_of(false, 'o2') == [['r']]


@case('04 (no ...) sees the finished state, whatever order the rules are written in')
def _():
    lib = rule('late', '(no (e a))', '(choose o2)') + rule('makes-e', '(p a)', '(add (e a))')
    r = run(lib, program(fact('(p a)')))
    return r['chains'] == []


@case('05 a cycle through (no ...) is rejected')
def _():
    lib = rule('x', '(w ?y) (no (e ?y))', '(add (d ?y))') + rule('y', '(w ?y) (no (d ?y))', '(add (e ?y))')
    r = run(lib, program())
    return r['status'] == 'rejected' and 'cycle' in r['reason']


@case('06 an undeclared predicate is rejected before anything runs')
def _():
    r = run(rule('r', '(pp ?x)', '(choose o1)'), program())
    return r['status'] == 'rejected' and 'not declared' in r['reason']


@case('07 a variable in (then ...) must be bound in (when ...)')
def _():
    r = run(rule('r', '(p a)', '(add (d ?z))'), program())
    return r['status'] == 'rejected' and 'not bound' in r['reason']


@case('08 a rule may not add a person fact (rules cannot make evidence)')
def _():
    r = run(rule('r', '(w ?x)', '(add (p ?x))'), program())
    return r['status'] == 'rejected' and 'only add derived' in r['reason']


@case('09 a misspelled constant is rejected, not read as true (v0.4 read a bare symbol as true)')
def _():
    r = run(rule('r', '(p aa)', '(choose o1)'), program())
    return r['status'] == 'rejected' and 'declared constant' in r['reason']


@case('10 a program may not state a derived fact')
def _():
    r = run(rule('r', '(d a)', '(choose o1)'), program('(preference (d a) (evidence E1))'))
    return r['status'] == 'rejected' and 'derived' in r['reason']


@case('11 two derivations of the same conclusion give two chains')
def _():
    lib = rule('from-p', '(p ?x)', '(add (d ?x))') + rule('from-w', '(w ?x)', '(add (d ?x))') + rule('c', '(d a)', '(choose o1)')
    r = run(lib, program(fact('(p a)') + '(world (w a))'))
    return sorted(rules_of(r, 'o1')) == [['from-p', 'c'], ['from-w', 'c']]


@case('12 targets are never facts: no rule can read the stated choice')
def _():
    r = run(rule('r', '(p a)', '(choose o1)'), program(extra='(statements (choice o1 (words "I choose o1") (evidence E9)))'))
    return r['chains'] == [] and r['targets'][0]['reproduced_by'] == 0


@case('13 a hypothesis fact is an assumption: chains say whether they need it true or false')
def _():
    lib = rule('out', '(p a)', '(add (ruled-out o1))') + rule('take-o1', '(q a) (no (ruled-out o1))', '(choose o1)') \
        + rule('left', '(only-remaining ?o)', '(choose ?o)')
    r = run(lib, program(fact('(q a)') + '(preference (p a) (words "w") (evidence E2) (hypothesis "other reading"))'))
    got = {c['option']: [a['assumed'] for a in c['assumes']] for c in r['chains']}
    return got == {'o1': ['false'], 'o2': ['true']} and r['prediction']['answer'] is None


@case('14 only-remaining chooses the one option not ruled out, and the chain shows why the others were')
def _():
    lib = rule('out', '(p ?x)', '(add (ruled-out o1))') + rule('left', '(only-remaining ?o)', '(choose ?o)')
    r = run(lib, program(fact('(p a)')))
    return rules_of(r, 'o2') == [['out', 'left']]


@case('15 choosing something that is not an option is rejected')
def _():
    r = run(rule('r', '(p a)', '(choose o9)'), program(fact('(p a)')))
    return r['status'] == 'rejected' and 'not an option' in r['reason']


@case('16 a person fact needs the person\'s words')
def _():
    r = run(rule('r', '(p a)', '(choose o1)'), program('(preference (p a) (evidence E1))'))
    return r['status'] == 'rejected' and 'words' in r['reason']


@case('17 prediction: the chain using more person facts wins; equal chains to different options tie')
def _():
    lib = rule('one', '(p a)', '(choose o1)') + rule('two', '(p a) (q a)', '(choose o2)')
    ms = '(answer-with most-specific-chain)'
    win = run(lib, program(fact('(p a)') + fact('(q a)'), extra=ms))
    tie_lib = rule('one', '(p a)', '(choose o1)') + rule('other', '(q a)', '(choose o2)')
    tie = run(tie_lib, program(fact('(p a)') + fact('(q a)'), extra=ms))
    return win['prediction']['answer'] == 'o2' and tie['prediction']['answer'] is None and 'tie' in tie['prediction']['note']


@case('18 a program may not contain a rule: rules live only in the shared library')
def _():
    r = run(rule('r', '(p a)', '(choose o1)'), program(fact('(p a)'), extra=rule('mine', '(p a)', '(choose o2)')))
    return r['status'] == 'rejected' and 'shared library' in r['reason']


@case('19 a rule that rules an option out is reported, though it appears in no chain to the choice that remains')
def _():
    lib = rule('out', '(p a)', '(add (ruled-out o1))') + rule('take', '(q a) (no (ruled-out o2))', '(choose o2)')
    r = run(lib, program(fact('(p a)') + fact('(q a)')))
    elim = [(e['option'], [s['rule'] for s in e['steps']]) for e in r['eliminations']]
    return rules_of(r, 'o2') == [['take']] and elim == [('o1', ['out'])]


TWO = rule('one', '(p a)', '(choose o1)') + rule('two', '(q a)', '(choose o2)')


@case('20 a chain contradicting the person\'s statement fails and is excluded from the prediction')
def _():
    r = run(TWO, program(fact('(p a)') + fact('(q a)'), extra='(statements (choice o2 (words "o2 please") (evidence E9)))'))
    status = {c['option']: c['status'] for c in r['chains']}
    return status == {'o1': 'contradicts the statement', 'o2': 'consistent'} and r['prediction']['answer'] == 'o2'


@case('21 the latest statement binds: an earlier one that was replaced does not')
def _():
    t = '(statements (choice o2 (words "no") (evidence E8) (turn 3)) (choice o1 (words "ok, yes") (evidence E9) (turn 9)))'
    r = run(TWO, program(fact('(p a)') + fact('(q a)'), extra=t))
    return r['binding_statement']['words'] == 'ok, yes' and r['prediction']['answer'] == 'o1'


@case('22 a statement naming no amount allows each option it lists')
def _():
    r = run(TWO, program(fact('(p a)') + fact('(q a)'), options='(o1) (o2) (o3)',
                         extra='(statements (choice (one-of o1 o2) (words "I will") (evidence E9)))'))
    return {c['status'] for c in r['chains']} == {'consistent'} and r['targets'][0]['reproduced_by'] == 2


@case('23 when no chain agrees with the statement, there is no prediction, and the output says why')
def _():
    r = run(rule('one', '(p a)', '(choose o1)'), program(fact('(p a)'), extra='(statements (choice o2 (words "no") (evidence E9)))'))
    return r['prediction']['answer'] is None and 'agrees with' in r['prediction']['note'] and r['consistent_chains'] == 0


@case('24 distinct paths: reorderings of the same firings are one path, and different facts make different paths')
def _():
    lib = (rule('out1', '(p a)', '(add (ruled-out o1))') + rule('out2', '(q a)', '(add (ruled-out o2))')
           + rule('left', '(only-remaining ?o)', '(choose ?o)') + rule('why', '(w a)', '(choose o3)'))
    r = run(lib, program(fact('(p a)') + fact('(q a)') + '(world (w a))', options='(o1) (o2) (o3)'))
    kinds = sorted((c['kind'], c['variants']) for c in r['chains'])
    return r['derivations'] >= len(r['chains']) and kinds == [('elimination', 1), ('support', 1)]


@case('25 an event happened: it cannot be a hypothesis')
def _():
    r = run(rule('r', '(ev a)', '(choose o1)'), program('(event (ev a) (words "w") (evidence E1) (hypothesis "other"))'))
    return r['status'] == 'rejected' and 'event happened' in r['reason']


@case('26 a statement is never read by a rule, and is never a fact')
def _():
    read = run(rule('r', '(ok a)', '(choose o1)'), program())
    fact = run(rule('r', '(p a)', '(choose o1)'), program('(preference (ok a) (words "w") (evidence E1))'))
    return read['status'] == 'rejected' and 'never read by rules' in read['reason'] and fact['status'] == 'rejected' and 'statements' in fact['reason']


@case('27 approval constrains: a chain resting on a fact that conflicts with it fails')
def _():
    lib = rule('from-p', '(p a)', '(choose o2)') + rule('from-q', '(q a)', '(choose o1)')
    r = run(lib, program(fact('(p a)') + fact('(q a)'), extra='(statements (judgment (ok a) (words "they do great work") (evidence E5)))'))
    st = {c['option']: c['status'] for c in r['chains']}
    return st == {'o2': 'conflicts with an approval', 'o1': 'consistent'} and r['prediction']['answer'] == 'o1'


@case('28 an event with an uncertain reading: the search runs with one reading or its alternative, never neither')
def _():
    lib = rule('one', '(ev a)', '(choose o1)') + rule('two', '(ev b)', '(choose o2)')
    r = run(lib, program('(event (ev a) (words "w") (evidence E1) (hypothesis "it named b") (alternative (ev b)))'))
    got = {c['option']: [a['assumed'] for a in c['assumes']] for c in r['chains']}
    return got == {'o1': ['true'], 'o2': ['false']}


@case('29 a conflict can depend on world facts: approving a goal conflicts with doubting an option that serves it')
def _():
    import re as _re
    lib = rule('from-p', '(p o2)', '(choose o2)') + rule('from-q', '(q a)', '(choose o1)')
    t = LIB.replace('(conflicts (ok ?x) (p ?x))', '(conflicts (ok ?g) (p ?o) (when (w ?g)))')
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / 'lib.dsl').write_text(t % lib)
        prog = program(fact('(p o2)') + fact('(q a)') + '(world (w a))',
                       extra='(statements (judgment (ok a) (words "good cause") (evidence E5)))').replace('"LIB"', '"lib.dsl"')
        r = json.loads(subprocess.run(['racket', str(RUN)], input=prog, capture_output=True, text=True, cwd=d).stdout)
    st = {c['option']: c['status'] for c in r['chains']}
    return st == {'o2': 'conflicts with an approval', 'o1': 'consistent'}


def tfact(atom, turn):
    return f'({kind_of(atom)} {atom} (words "w") (evidence E{turn}) (turn {turn}))'


# v0.3: a reason for an option (d) meets a reason against it (e); the later one is in force
WEIGH = (rule('for', '(p ?x)', '(add (d ?x))') + rule('against', '(q ?x)', '(add (e ?x))')
         + rule('overcome', '(d ?x) (e ?x) (later (d ?x) (e ?x))', '(choose o1)'))


@case('30 (later A B): a reason for that comes after the reason against is in force, and the chain shows both turns')
def _():
    r = run(WEIGH, program(tfact('(p a)', 7) + tfact('(q a)', 3)))
    uses = [u for c in r['chains'] for s in c['steps'] for u in s['uses']]
    return sorted(rules_of(r, 'o1')[0][:2]) == ['against', 'for'] and len(rules_of(r, 'o1')) == 1 \
        and any(u.startswith('later: (d a) at turn 7, after (e a) at turn 3') for u in uses)


@case('31 (later A B) fails at the same turn or earlier; a derived atom takes the latest turn of all its derivations')
def _():
    same = run(WEIGH, program(tfact('(p a)', 5) + tfact('(q a)', 5)))
    earlier = run(WEIGH, program(tfact('(p a)', 4) + tfact('(q a)', 6)))
    two = run(WEIGH + rule('against2', '(ev ?x)', '(add (e ?x))'), program(tfact('(p a)', 7) + tfact('(q a)', 3) + tfact('(ev a)', 9)))
    return same['chains'] == [] and earlier['chains'] == [] and two['chains'] == []


@case('32 open_with names the other options the rules also chose, so a chain that leaves the choice open says so')
def _():
    both = run(rule('r1', '(p a)', '(choose o1)') + rule('r2', '(p a)', '(choose o2)'), program(fact('(p a)')))
    one = run(rule('r1', '(p a)', '(choose o1)'), program(fact('(p a)')))
    return {c['option']: c['open_with'] for c in both['chains']} == {'o1': ['o2'], 'o2': ['o1']} \
        and one['chains'][0]['open_with'] == []


@case('33 each chain weighs its own reason: a reason for from before the reason against does not overcome it, even when another, later one does')
def _():
    lib = WEIGH.replace("'(choose o1)'", "'(choose o1)'") + rule('for2', '(ev ?x)', '(add (d ?x))')
    r = run(lib, program(tfact('(p a)', 2) + tfact('(q a)', 5) + tfact('(ev a)', 8)))
    used = [sorted(f['fact'] for f in c['facts']) for c in r['chains']]
    return used == [['(ev a)', '(q a)']]


@case('34 an event after the first statement of the choice is said after it; any other fact voiced after it is listed apart')
def _():
    r = run(rule('r1', '(p a)', '(choose o1)'), program(tfact('(p a)', 9), extra='(statements (choice o1 (words "yes") (evidence E4) (turn 4)))'))
    return r['chains'][0]['said_after_the_choice'] == [] and r['chains'][0]['voiced_after_the_choice'] == ['(p a)'] \
        and run(rule('r1', '(ev a)', '(choose o1)'), program(tfact('(ev a)', 9), extra='(statements (choice o1 (words "yes") (evidence E4) (turn 4)))'))['chains'][0]['said_after_the_choice'] == ['(ev a)']



@case('35 (all-others ?o PRED): an option is chosen when every other option has PRED, and the chain shows each of them')
def _():
    lib = rule('no-take', '(p ?x)', '(add (d ?x))') + rule('the-rest', '(all-others ?o d)', '(choose ?o)')
    both = run(lib.replace('(p ?x)', '(p ?x)'), program(fact('(p o1)'), options='(o1) (o2) (o3)') .replace('(preferences ', '(preferences ' + fact('(p o2)')))
    one = run(lib, program(fact('(p o1)'), options='(o1) (o2) (o3)'))
    return rules_of(both, 'o3') == [['no-take', 'no-take', 'the-rest']] and one['chains'] == []



@case('36 copies of one sentence (same evidence, same predicate) are one hypothesis, held or not together')
def _():
    h = lambda a: f'({kind_of(a)} {a} (words "w") (evidence E3) (hypothesis "other reading of {a}"))'
    lib = rule('r1', '(p o1) (p o2)', '(choose o1)') + rule('r2', '(p o1) (no (p o2))', '(choose o2)')
    r = run(lib, program(h('(p o1)') + h('(p o2)')))
    return [c['option'] for c in r['chains']] == ['o1'] and len(r['chains'][0]['assumes']) == 2



@case('37 the same fact written twice, both times as a hypothesis: a chain using it still says it assumes it')
def _():
    h = lambda e: f'(preference (p a) (words "w") (evidence {e}) (hypothesis "other {e}"))'
    r = run(rule('r', '(p a)', '(choose o1)'), program(h('E1') + h('E2')))
    return len(r['chains']) == 1 and r['chains'][0]['assumes'] != []


@case('38 a fact citing the words of a statement is flagged, and neither it nor a fact said after the choice counts toward the prediction')
def _():
    lib = rule('r1', '(p a)', '(choose o1)') + rule('r2', '(q a) (ev a)', '(choose o2)')
    prog = program('(preference (p a) (words "w") (evidence E1) (turn 1))' + '(belief (q a) (words "w") (evidence E5) (turn 5))'
                   + '(event (ev a) (words "w") (evidence E9) (turn 9))',
                   extra='(statements (choice (one-of o1 o2) (words "yes") (evidence E5) (turn 5)))')
    r = run(lib, prog)
    c2 = [c for c in r['chains'] if c['option'] == 'o2'][0]
    return c2['from_a_statement'] == ['(q a)'] and c2['said_after_the_choice'] == ['(ev a)'] and r['prediction']['answer'] == 'o1'



@case('39 each item is written as its kind: a belief written as a preference is rejected, and so is the v0.4 (facts ...)')
def _():
    wrong = run(rule('r', '(q a)', '(choose o1)'), program() .replace('(asks "?")', '(asks "?") (preferences (preference (q a) (words "w") (evidence E1)))'))
    old = run(rule('r', '(q a)', '(choose o1)'), program().replace('(asks "?")', '(asks "?") (facts (fact (q a) (words "w") (evidence E1)))'))
    right = run(rule('r', '(q a)', '(choose o1)'), program(fact('(q a)')))
    return (wrong['status'] == 'rejected' and 'written (belief' in wrong['reason'] and old['status'] == 'rejected'
            and 'by kind' in old['reason'] and [c['option'] for c in right['chains']] == ['o1'])



@case('40 (because ...) records the cause the person gives; the cause must be an item too, and chains show the link')
def _():
    ok = run(rule('r', '(p a)', '(choose o1)'), program('(preference (p a) (words "w") (evidence E2) (turn 2) (because (ev a)))'
                                                        + '(event (ev a) (words "since") (evidence E2) (turn 2))'))
    missing = run(rule('r', '(p a)', '(choose o1)'), program('(preference (p a) (words "w") (evidence E2) (because (ev a)))'))
    return (ok['reasons'] == [{'fact': '(p a)', 'because': ['(ev a)'], 'words': 'w', 'turn': 2}]
            and ok['chains'][0]['facts'][0]['because'] == ['(ev a)']
            and missing['status'] == 'rejected' and 'must also be an item' in missing['reason'])



@case('41 only the person\'s choice binds: another participant\'s declared choice is recorded as theirs')
def _():
    lib = rule('r1', '(p a)', '(choose o1)') + rule('r2', '(q a)', '(choose o2)')
    r = run(lib, program(fact('(p a)') + fact('(q a)'),
                         extra='(statements (choice o2 (by persuader) (words "I will do o2") (evidence E3) (turn 3)) (choice o1 (words "o1 for me") (evidence E4) (turn 4)))'))
    st = {c['option']: c['status'] for c in r['chains']}
    return (st == {'o1': 'consistent', 'o2': 'contradicts the statement'} and r['binding_statement']['option'] == 'o1'
            and [c['by'] for c in r['statements']['choices']] == ['persuader', 'person'])


@case('42 a reason states an item in the library\'s terms: rules read it, and a chain through it is through a stated reason')
def _():
    lib = rule('r1', '(q a)', '(choose o2)') + rule('r2', '(p a)', '(choose o2)')
    r = run(lib, program(fact('(p a)'),
            extra='(statements (choice o2 (words "no") (evidence E9) (turn 9)) (reason (for E9) (q a) (words "because q") (evidence E9) (turn 9)))'))
    bad = run(lib, program(fact('(p a)'), extra='(statements (reason (for E7) (q a) (evidence E7)))'))
    text = run(lib, program(fact('(p a)'), extra='(statements (choice o2 (evidence E9)) (reason (for E9) (says "x") (evidence E9)))'))
    via = {tuple(s['rule'] for s in c['steps']): c['strength']['through_reason'] for c in r['chains']}
    return (r['stated_reasons'][0]['atom'] == '(q a)' and via == {('r1',): ['(q a)'], ('r2',): []}
            and [c['steps'][0]['rule'] for c in r['chains'] if c['strongest']] == ['r1'] and r['prediction']['answer'] == 'o2'
            and bad['status'] == 'rejected' and text['status'] == 'rejected' and 'library' in text['reason'])


@case('43 a claim states an item that rules read, with who said it; (approval ...) is rejected in favour of (judgment ...)')
def _():
    r = run(rule('r1', '(p a)', '(choose o1)'), program(extra='(statements (claim (p a) (by persuader) (words "a is p") (evidence E2) (turn 2)))'))
    old = run(rule('r1', '(p a)', '(choose o1)'), program(fact('(p a)'), extra='(statements (approval (ok a) (words "w") (evidence E5)))'))
    return (r['statements']['claims'][0]['by'] == 'persuader' and r['statements']['claims'][0]['atom'] == '(p a)'
            and [c['option'] for c in r['chains']] == ['o1'] and old['status'] == 'rejected' and 'judgment' in old['reason'])


@case('44 strongest chains: repetition corroborates, and fewer open readings beat more')
def _():
    lib = rule('r1', '(p a)', '(choose o1)') + rule('r2', '(q a)', '(choose o2)')
    rep = run(lib, program('(preference (p a) (words "p") (evidence E1) (turn 1)) (preference (p a) (words "p again") (evidence E3) (turn 3))' + fact('(q a)')))
    hyp = run(lib, program('(preference (p a) (words "p") (evidence E1) (hypothesis "maybe not"))' + fact('(q a)')))
    return (rep['prediction']['answer'] == 'o1' and [c['strength']['corroboration'] for c in rep['chains']] == [2, 1]
            and hyp['prediction']['answer'] == 'o2')


@case('45 an item said at several turns counts from the earliest: an event said before and after the choice is not after it')
def _():
    r = run(rule('r1', '(ev a)', '(choose o1)'), program('(event (ev a) (words "early") (evidence E2) (turn 2)) (event (ev a) (words "late") (evidence E9) (turn 9))',
                                                        extra='(statements (choice o1 (words "yes") (evidence E5) (turn 5)))'))
    c = r['chains'][0]
    return c['said_after_the_choice'] == [] and c['facts'][0]['turn'] == 2 and c['strength']['corroboration'] == 2


def concept(name, params, body, value=None):
    return f'(define-concept {name} ({params}) (level 1) (says "{name}") (source "test") {body}' + (f' (value {value})' if value else '') + ')'


def run_lib(extra_decl, lib_rules, prog):
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / 'lib.dsl').write_text(LIB % (extra_decl + lib_rules))
        out = subprocess.run(['racket', str(RUN)], input=prog.replace('"LIB"', '"lib.dsl"'), capture_output=True, text=True, cwd=d).stdout
    return json.loads(out)


@case('46 a concept is an executable function over observations; a rule reads it, and the chain shows the concept step')
def _():
    c = concept('both', '?x', '(p ?x) (q ?x)')
    r = run_lib(c, rule('use', '(both a)', '(choose o1)'), program(fact('(p a)') + fact('(q a)')))
    none = run_lib(c, rule('use', '(both a)', '(choose o1)'), program(fact('(p a)')))
    return [[s['rule'] for s in ch['steps']] for ch in r['chains']] == [['both', 'use']] and none['chains'] == []


@case('47 a concept with a numeric value: count, then a threshold in a rule')
def _():
    c = concept('times-asked', '', '(count (ev ?x) ?n)', value='?n')
    lib = rule('pressed', '(times-asked ?n) (threshold ?n 2)', '(choose o1)')
    two = run_lib(c, lib, program(fact('(ev a)') + fact('(ev b)')))
    one = run_lib(c, lib, program(fact('(ev a)')))
    return [ch['option'] for ch in two['chains']] == ['o1'] and one['chains'] == []


@case('48 time: (at P ?t) binds the turn it was first said, and before/after order two observations')
def _():
    c = concept('p-then-q', '?x', '(at (p ?x) ?t1) (at (q ?x) ?t2) (before ?t1 ?t2)')
    lib = rule('use', '(p-then-q a)', '(choose o1)')
    good = run_lib(c, lib, program(tfact('(p a)', 2) + tfact('(q a)', 5)))
    bad = run_lib(c, lib, program(tfact('(p a)', 6) + tfact('(q a)', 5)))
    return [ch['option'] for ch in good['chains']] == ['o1'] and bad['chains'] == []


@case('49 or: one concept, two definitions, either suffices')
def _():
    c = concept('either', '?x', '(or (and (p ?x)) (and (q ?x)))')
    lib = rule('use', '(either a)', '(choose o1)')
    return [ch['option'] for ch in run_lib(c, lib, program(fact('(q a)')))['chains']] == ['o1'] \
        and [ch['option'] for ch in run_lib(c, lib, program(fact('(p a)')))['chains']] == ['o1']


@case('50 forall and not: every p is also q; nothing is ev')
def _():
    c = concept('all-q', '', '(forall (p ?x) (q ?x)) (not (ev b))')
    lib = rule('use', '(all-q)', '(choose o1)')
    yes = run_lib(c, lib, program(fact('(p a)') + fact('(q a)') + '(event (not (ev b)) (words "w") (evidence E1))'))
    no = run_lib(c, lib, program(fact('(p a)') + fact('(p b)') + fact('(q a)') + '(event (not (ev b)) (words "w") (evidence E1))'))
    return [ch['option'] for ch in yes['chains']] == ['o1'] and no['chains'] == []


@case('51 supports / satisfies / violates read the world: an option serves a goal that has, or lacks, a property')
def _():
    c = concept('good-for', '?o', '(option ?o) (supports ?o a) (satisfies a b)') + concept('bad-for', '?o', '(option ?o) (supports ?o a) (violates a b)')
    lib = rule('use', '(good-for ?o)', '(choose ?o)') + rule('avoid', '(bad-for ?o)', '(choose o2)')
    has = run_lib(c, lib, program('(world (serves o1 a) (has-property a b))'))
    lacks = run_lib(c, lib, program('(world (serves o1 a))'))
    return [ch['option'] for ch in has['chains']] == ['o1'] and [ch['option'] for ch in lacks['chains']] == ['o2']


@case('52 arithmetic and aggregation: difference, compare, sum, max, min over numeric observations')
def _():
    c = (concept('total', '', '(sum (amt ?x ?v) ?v ?s)', value='?s') + concept('top', '', '(max (amt ?x ?v) ?v ?m)', value='?m')
         + concept('low', '', '(min (amt ?x ?v) ?v ?m)', value='?m'))
    lib = rule('use', '(total ?s) (top ?m) (low ?l) (difference ?m ?l ?d) (equal ?s 3) (equal ?d 1) (compare ?m ?l ?c) (equal ?c 1)', '(choose o1)')
    r = run_lib(c, lib, program('(state (amt a 1) (words "w") (evidence E1)) (state (amt b 2) (words "w") (evidence E2))'))
    return [ch['option'] for ch in r['chains']] == ['o1']


@case('53 (conflicts A B) holds when the library declares the two in conflict')
def _():
    c = concept('clash', '?x', '(p ?x) (conflicts (ok ?x) (p ?x))')
    r = run_lib(c, rule('use', '(clash a)', '(choose o1)'), program(fact('(p a)')))
    return [ch['option'] for ch in r['chains']] == ['o1']


@case('54 new observation kinds: goals, relations and actions are sections; an item must match the kind of its predicate')
def _():
    r = run(rule('use', '(gl a)', '(choose o1)'), program('(goal (gl a) (words "w") (evidence E1))'))
    bad = run(rule('use', '(gl a)', '(choose o1)'), program().replace('(asks "?")', '(asks "?") (states (state (gl a) (words "w") (evidence E1)))'))
    return [ch['option'] for ch in r['chains']] == ['o1'] and bad['status'] == 'rejected' and 'written (goal' in bad['reason']


@case('55 a concept may read a judgment (an observation), with its turn; an ordinary rule still may not')
def _():
    c = concept('then-approved', '?x', '(at (p ?x) ?t1) (at (ok ?x) ?t2) (before ?t1 ?t2)')
    prog = program(tfact('(p a)', 2), extra='(statements (judgment (ok a) (words "good") (evidence E5) (turn 5)))')
    r = run_lib(c, rule('use', '(then-approved a)', '(choose o1)'), prog)
    bad = run(rule('use', '(ok a)', '(choose o1)'), prog)
    # the chain exists; it conflicts with the judgment, as the test library declares (ok x) and (p x) in conflict
    return [ch['option'] for ch in r['chains']] == ['o1'] and r['chains'][0]['status'] == 'conflicts with an approval' \
        and bad['status'] == 'rejected'


@case('56 argument types: a variable used as a goal in one place and a property in another is rejected; like for like is accepted')
def _():
    decl = ('(predicate need 2 person (category state) (args agent goal) (says "?1 is moved by the need behind ?2"))'
            '(predicate req 2 person (category preference) (args agent property) (says "?1 requires ?2"))'
            '(predicate prop 2 world (args goal property) (says "goal ?1 has ?2"))'
            '(predicate gserves 2 world (args option goal) (says "?1 serves ?2"))')
    body = '(option ?o) (gserves ?o ?g) (no (prop ?g ?q))'
    bad = run_lib(decl, rule('meaningless', '(need person ?q) ' + body, '(choose ?o)'), program())
    good = run_lib(decl, rule('requirement', '(req person ?q) ' + body, '(choose ?o)'), program())
    return bad['status'] == 'rejected' and 'is a goal in one place and a property' in bad['reason'] and good['status'] == 'ok'


@case('57 a reason the person states for the choice in a later turn answers it: it counts from the choice, not after it')
def _():
    lib = rule('r1', '(ev a)', '(choose o1)')
    choice = '(choice o1 (words "no") (evidence E4) (turn 4))'
    plain = run(lib, program(tfact('(ev a)', 9), extra=f'(statements {choice})'))['chains'][0]
    answered = run(lib, program(tfact('(ev a)', 9), extra=f'(statements {choice} (reason (for E4) (ev a) (words "because") (evidence E9) (turn 9)))'))['chains'][0]
    return plain['said_after_the_choice'] == ['(ev a)'] and not plain['strength']['clean'] \
        and answered['said_after_the_choice'] == [] and answered['voiced_after_the_choice'] == [] and answered['strength']['clean'] \
        and answered['strength']['through_reason'] == ['(ev a)']

if __name__ == '__main__':
    failed = 0
    for name, f in CASES:
        try:
            good = f()
        except Exception as e:  # a crash is a failure, shown with its reason
            good, name = False, f'{name}  ({e})'
        failed += not good
        print('pass' if good else 'FAIL', name)
    print(f'{len(CASES) - failed} of {len(CASES)} pass')
    sys.exit(1 if failed else 0)
