import nbformat as nbf

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))
ask = lambda: cells.append(nbf.v4.new_code_cell("%prompt"))

md(r"""
# The evaluation pilot: what went wrong, run live

**Snapshot 2026-09-24 · DSL decision-v0.2 (unchanged) · inventory v0.6 · pilot v0.1**

Twelve book records were run through the seven evaluation steps, with programs written in the real
DSL:
1. requirements written before the programs;
2. a program per record;
3. a translation back to English by someone who never saw the book;
4. changed and deleted premises;
5. execution against the expected results;
6. two judges;
7. a report.

This notebook shows the problems that run exposed. Each one is shown by executing the actual interpreter,
`lib/representation/run.rkt`, on the pilot's programs.

The [previous notebook](01_cases_and_expectations.ipynb) explains what each case *should* produce, using
plain Python reference calculations. This one shows what the DSL *actually* produces.

| What was measured | Result |
|---|---|
| Book meaning items that came back from the program **with its names** | **32 of 66** (both judges agree) |
| The same, from the **same programs with every name replaced by a token** | **4 of 66** |
| Book results the program derived from its premises | 10 of 26 |
| Book results the program matched but **copied** (they survive deleting their premise) | 2 of 26 |
| Book results the language cannot produce at all | 8 of 26 |

The first code cell below recomputes these numbers from the saved pilot files. The full write-up is the
[pilot report](../../../../design/evaluation-pilot/v0.1/PILOT-REPORT.md).
""")

md(r"""
## How to use this notebook

Select the **SolveIt (GPT-5.6)** kernel and use Restart & Run All. Every example runs the installed Racket
interpreter; nothing is simulated. Each problem has:
- a **Predict** question;
- the run;
- a **Change it** cell where one line of the program is edited and rerun.

Edit the `new` text in those cells to try your own variation. Empty `%prompt` cells make no model call. With a
plain Python kernel, skip them.
""")

code(r"""
import json, re, subprocess
from pathlib import Path
from IPython.display import Markdown, display

ROOT = next(p for p in (Path.cwd(), *Path.cwd().parents)
            if (p / 'lib/representation/decision-v0.2/GRAMMAR.md').is_file())
PILOT = ROOT / 'design/evaluation-pilot/v0.1'

def program(record, scrambled=False):
    folder = 'programs-scrambled' if scrambled else 'programs'
    return (PILOT / folder / f'{record}.dsl').read_text()

def run(source):
    # The real interpreter; a rejected program comes back as {'status': 'rejected', 'reason': ...}.
    done = subprocess.run(['racket', str(ROOT / 'lib/representation/run.rkt')],
                          input=source, text=True, capture_output=True, timeout=60, cwd=ROOT)
    return json.loads(done.stdout)

def short(value):
    # One readable line per result: a chosen option, a quantity with its unit and role, or the raw value.
    if isinstance(value, dict) and 'option' in value:
        checks = ', '.join(f"{c['rule']}: {c['judgment'] if c['status'] == 'ok' else c['status']}"
                           for c in value.get('checks', []))
        chosen = f"chooses {value['option']}" if value['option'] else 'no option chosen'
        return chosen + (f"  (check {checks})" if checks else '')
    if isinstance(value, dict) and 'unit' in value:
        return f"{value['value']} {value['unit'] or ''} [{value['role']}]"
    return json.dumps(value, ensure_ascii=False)[:120]

def table(headers, rows):
    clean = lambda v: str(v).replace('|', '&#124;').replace('\n', '<br>')
    lines = ['| ' + ' | '.join(headers) + ' |', '|' + '---|' * len(headers)]
    lines += ['| ' + ' | '.join(clean(v) for v in row) + ' |' for row in rows]
    display(Markdown('\n'.join(lines)))

def show(source, only=None):
    result = run(source)
    if result.get('status') == 'rejected':
        table(['program', 'reason'], [['rejected', result['reason']]])
        return
    rows = []
    for q in result['queries']:
        if only and q['id'] not in only:
            continue
        r = q['result']
        rows.append([q['id'], r['status'], short(r['value']) if r['status'] == 'ok' else '', r.get('reason') or ''])
    table(['query', 'status', 'result', 'reason'], rows)

def change(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f'The text to replace must occur exactly once; found {source.count(old)}.')
    return source.replace(old, new)

print('Interpreter:', ROOT / 'lib/representation/run.rkt')
""")

code(r"""
# Recompute the headline numbers from the saved pilot files.
key = json.loads((PILOT / 'judging-key.json').read_text())
judges = [json.loads((PILOT / f'judging/judge-{i}.json').read_text()) for i in (1, 2)]
rows, totals = [], {'named': [0, 0], 'scrambled': [0, 0]}
for case, k in sorted(key.items(), key=lambda kv: kv[1]['record']):
    row = [k['record']]
    for version in ('named', 'scrambled'):
        label = 'X' if k['X'] == version else 'Y'
        items = judges[0][case][label]['items']
        both = sum(1 for m in items
                   if items[m]['mark'] == 'kept' and judges[1][case][label]['items'][m]['mark'] == 'kept')
        totals[version][0] += both; totals[version][1] += len(items)
        row.append(f'{both} of {len(items)}')
    rows.append(row)
rows.append(['**all 12**', f"**{totals['named'][0]} of {totals['named'][1]}**",
             f"**{totals['scrambled'][0]} of {totals['scrambled'][1]}**"])
table(['record', 'kept, with names', 'kept, names scrambled'], rows)
""")

md(r"""
"Kept" means both judges found that item's meaning, unchanged, in a translation written without the book.
Judge 1 was Opus and judge 2 was Sonnet. They agreed on 112 of 132 marks.

---
## Problem 1 — the names carry the meaning, not the language

**Book (Baron p.518).** Two vases in one box, so both are damaged or neither is. Insuring either pays \$200.
Premiums are \$12 for the vase you love and \$10 for the other, and you can insure only one. Most subjects
insured the loved vase.

Below is the pilot's program for this case, first as written and then with every name and string replaced by
n1, n2 … and s1, s2 …. The language's own keywords (`dimension`, `shift`, `decision`, `>` …) are untouched.

**Predict:** the two copies compute the same things. How much of the vase story could a reader recover from
the second copy alone?
""")

code(r"""
print(program('TD-P465'))
print('----- the same program, names scrambled -----')
print(program('TD-P465', scrambled=True))
""")

code(r"""
named, scrambled = run(program('TD-P465')), run(program('TD-P465', scrambled=True))
table(['query (named copy)', 'named result', 'scrambled result'],
      [[a['id'], short(a['result']['value']), short(b['result']['value'])]
       for a, b in zip(named['queries'], scrambled['queries'])])
""")

md(r"""
**Read the result.** The numbers are identical: 188 against 190 if damaged, and a dominance check that comes out
true. In the scrambled copy the chosen option is simply `n24`, and "vase", "premium" and "loved" are gone. The
language's structure says only "two starting amounts shifted by the same amount, compared in two states".

Here is what the two blind translators wrote for the four-card task (TD-P05). The names were the only
difference between their inputs:
""")

code(r"""
def section(record, version):
    # The translators wrote numbered sections; keep the text between "Conclusions" and "Qualifications".
    text = (PILOT / 'back-translations' / version / f'{record}.md').read_text()
    body = text.split('Conclusions', 1)[1].split('Qualifications', 1)[0]
    return re.sub(r'[\s*#]*\d+\.[\s*#]*$', '', body.lstrip(' *#:.\n5').rstrip(' *#\n'))

for version in ('named', 'scrambled'):
    print(f'=== translator given the {version} program ===')
    print(section('TD-P05', version)[:900], '\n')
""")

md(r"""
**Feedback.** The first translator can say which cards to turn: A and 7. The second can only report four
formulas (n17 … n20) that came out true, false, false, true, and options n22 and n23. What that means ("which cards to turn") lived in names like `card-a`
and `vowel`.

This matters for the evaluation. Back-translation was meant to test whether the *DSL* preserves meaning.
With names intact it mostly tests whether English identifiers do. Across all 12 records the structure plus
the language's definitions returned 4 of 66 meaning items.
""")
ask()

md(r"""
---
## Problem 2 — a matching number that was copied, not derived (TD-P08)

**Book (Baron pp.178–180).** A Z-ray test for umphitis. Table 7.2: the test can't change the treatment,
so it is worth **0**. Table 7.3: after a negative result you would withhold treatment, and the test is worth
**.1** (80 patients treated correctly instead of 70).

The program gets both numbers right. **Predict:** if we delete the treatment threshold (treat when
umphitis is more likely than not), which results should disappear?
""")

code(r"""
td08 = program('TD-P08')
show(td08)
""")

code(r"""
# Change it: delete the treatment threshold.
no_threshold = change(td08, '(bind threshold (value chance 1/2 probability))',
                            '(bind threshold (value chance ? probability))')
show(no_threshold)
""")

md(r"""
**Read the result.** Without the threshold, neither branch can choose an action (`no option chosen`, check
unknown), yet the test values **0 and .1 are still there**. They were computed from correct-rates that I typed in
for each branch (`t72-correct-if-negative 3/5` …). They were not computed from the action the branch
actually chooses.

The language has no way to say "the utility of this branch is the utility of whatever the branch decides".
So a program can match the book's numbers while its reasoning is disconnected. A check that only compares final
numbers passes this. Deleting a premise catches it.

**Try:** change `t72-after-negative` from `3/5` to `2/5`. The action flips to `skip`, but the test value
stays 0. By the book it should become .1.
""")

code(r"""
flip = change(td08, '(bind t72-after-negative (value chance 3/5 probability))',
                    '(bind t72-after-negative (value chance 2/5 probability))')
show(flip, only=['t72-action-after-negative', 't72-test-value'])
""")
ask()

md(r"""
---
## Problem 3 — the right answer is reachable only for the wrong reason (TD-P195)

**Book (Baron p.173).** Chamber-of-Commerce disease .8, Elks .2. Tetherscopy is positive in 90% with
Chamber and 20% without. The smear is positive in 90% with Elks and 10% without. Which single test?
The book picks **the smear**, because a *negative* smear points to Chamber: it is wrong about Elks patients
1 − .9 = **10%** of the time, against tetherscopy's 20%.

**Predict:** the program computes 1 − .9 and compares it with .2. What happens?
""")

code(r"""
td195 = program('TD-P195')
show(td195)
""")

md(r"""
**Read the result.** 1 − .9 is computed (0.1), but its type is *difference*, and `compare` refuses to set a
difference against a stated rate: "Expected value, received difference". The decision cannot resolve. Nothing
in DSL v0.2 turns "1 minus a rate" back into a rate, and there is no multiplication to compute the .90 against
.88 accuracy either (`condition` is unsupported).

Now the wrong-reason version. It compares a *different* stored number, P(positive smear | Chamber) = .1,
which happens to equal the right one:
""")

code(r"""
wrong_reason = change(td195,
    '(test (call compare smear-neg-if-elks teth-pos-if-not-chamber) less)',
    '(test (call compare smear-pos-if-not-elks teth-pos-if-not-chamber) less)')
show(wrong_reason, only=['chosen-test'])
""")

md(r"""
**Feedback.** It says "smear". A check that asks only "did the program pick the smear?" passes the version
whose reasoning is wrong, and fails the version whose reasoning is right but not expressible. This is why the
review asked for the expected *numbers* and the rule to be recorded (.90 against .88; choose the more likely
disease), not just the winner.
""")
ask()

md(r"""
---
## Problem 4 — arithmetic results change type

The same failure as in Problem 3, in its smallest form. The candy study (TD-P443): 25 children chose one bar at
a time, and 13 of them picked the same bar twice, so 25 − 13 = 12 picked two kinds. Compare that with the 13
children who chose together.

**Predict:** can the program compare 12 with 13?
""")

code(r"""
counts = '''(decision-model counts (version "decision-v0.2")
(dimension children "Children in a study condition" (ratio (child 1 0)))
(bind together-variety (value children 13 child))
(bind one-at-a-time-total (value children 25 child))
(bind one-at-a-time-same (value children 13 child))
(bind one-at-a-time-variety (call difference one-at-a-time-total one-at-a-time-same))
(query computed one-at-a-time-variety)
(query compare-counts (call compare together-variety one-at-a-time-variety)))'''
show(counts)
""")

md(r"""
**Read the result.** 12 is computed but typed as a *difference* (a change), not a count, so it can't be compared
with the count 13. The distinction between a position and a change is sometimes right: 20°C minus 10°C is not a
temperature. But for counts and probabilities, 25 − 13 children *is* a number of children, and 1 − p *is* a
probability. The language has no way to say so.

**Try:** replace the subtraction with a stated `(value children 12 child)`. The comparison then works, but
the 12 is now typed in by hand, which is Problem 2 again.
""")

code(r"""
typed_in = change(counts, '(bind one-at-a-time-variety (call difference one-at-a-time-total one-at-a-time-same))',
                          '(bind one-at-a-time-variety (value children 12 child))')
show(typed_in, only=['compare-counts'])
""")

md(r"""
---
## Problem 5 — a group cannot choose

Three records report what a *group* did or decided:
- "most subjects insured the loved vase" (TD-P465);
- "13 of 25 children picked the same bar" (TD-P443);
- "Carl and Leitha decide jointly" (DQ-P01).

**Predict:** can the program state that a group of subjects selected an option?
""")

code(r"""
group_choice = '''(decision-model group-choice (version "decision-v0.2")
(dimension insured "Vase covered by the one policy" (nominal loved other))
(decision insure-one
 (subject "which one vase to insure")
 (entity subjects group "most study subjects")
 (alternatives closed (option insure-loved (answer (value insured loved)))
                      (option insure-other (answer (value insured other))))
 (context (selected (ref subjects) (ref insure-loved) (time "study response")))
 (policy unknown (basis "Reported finding, Hsee and Kunreuther 2000")))
(query reported (call contexts insure-one)))'''
show(group_choice)
""")

md(r"""
**Read the result.** The whole program is rejected: `selected` accepts a *person* only (`prefer` does too). The
pilot had to drop the reported finding from TD-P465, and wrote Carl and Leitha's joint decision as two separate
personal selections.

**Try:** change `group` to `person` in the entity line. It runs, but it now says one person chose, which is
a different claim from "most subjects".
""")

code(r"""
show(change(group_choice, '(entity subjects group "most study subjects")',
                          '(entity subjects person "most study subjects")'))
""")
ask()

md(r"""
---
## Problem 6 — a rule set must end in a choice (TD-P327)

**Book (Baron p.358).** \$6 million on one heroic procedure could, if redirected to vaccination at \$1,000 per
life, save 6,000 lives, and that is better *if redirecting is possible*. "If redirecting is not an option, then
it is **not necessarily wrong** to spend this on one life." A private physician cannot redirect it.

**Predict:** what does the program return for the physician?
""")

code(r"""
td327 = program('TD-P327')
show(td327)
""")

md(r"""
**Read the result.** It *chooses* the heroic procedure. The book never chooses it. It only denies that it is
wrong. A policy in DSL v0.2 must end with `(otherwise OptionID)`, so "permitted but not required" can't be
returned. Also, 6,000 comes back as a bare number: the language has no count of lives.

**Try:** make redirection possible (a government rather than a physician). The choice flips to vaccination.
That part is derived correctly.
""")

code(r"""
show(change(td327, '(bind physician-can-redirect (value redirection impossible))',
                   '(bind physician-can-redirect (value redirection possible))'), only=['physician-result'])
""")

md(r"""
---
## Problem 7 — one rule, eight copies (TD-P05)

**Book (Baron p.88).** Cards A, K, 4, 7; rule "if a vowel on one side, then an even number on the other".
Turn A and 7. The program gets this right, and each card's answer depends on its visible face.

**Predict:** to test the *converse* rule (even → vowel), how many places in the program must change?
""")

code(r"""
td05 = program('TD-P05')
copies = td05.count('(value letter vowel)) (not (= ')
print('Places where "vowel → even" is spelled out:', copies)
show(td05)
""")

code(r"""
# Change only the first copy of the rule (card A, hidden number even) to the converse.
one_copy = change(td05,
    '(define a-could-violate (or (and (= (datum card-a-face) (value letter vowel)) (not (= (value parity even) (value parity even))))',
    '(define a-could-violate (or (and (= (value parity even) (value parity even)) (not (= (datum card-a-face) (value letter vowel))))')
show(one_copy)
""")

md(r"""
**Read the result.** Nothing changes. The rule is not one object that the cards consult: each card carries its
own hand-written copy (8 in all). The language has no way to declare a conditional once and apply it to each
card. So a reader, or a translator, can't point at "the rule", and changing it means editing every copy
consistently. The name scrambling in Problem 1 made this worse: with names gone, nothing tells you the eight
formulas are the same rule.
""")
ask()

md(r"""
---
## Problem 8 — assumptions live in strings that nothing reads (TD-P453)

**Book (Baron p.505).** Risk A: 10 deaths a year, known. Risk B: best guess 8, upper bound 16. Halving either
costs the same:
- by best guess, fund A (5 saved against 4);
- by upper bound, fund B (8 against 5).

The upper-bound rule loses one expected death a year, **assuming best guesses for unknown risks are
unbiased**, which the book says is untested.

This record is the pilot's best fit: every number is derived, and changing B's best guess flips the choice.
**Predict:** where does the "unbiased" assumption live, and what happens if we delete it?
""")

code(r"""
td453 = program('TD-P453')
show(td453)
""")

code(r"""
no_assumption = change(td453, 'go by the best guess; assumes best guesses for unknown risks are unbiased',
                              'go by the best guess')
show(no_assumption)
""")

md(r"""
**Read the result.** Identical. The assumption the whole conclusion depends on is part of a `basis` *string*. The
translator can read it, but no computation depends on it. The same holds for every source reason in the pilot's
policies ("Baron p.173: read a negative smear as indicating Chamber …"). Under the name-scrambling check
these strings become `s4`, `s11` …. That is part of why the scrambled copies kept 4 of 66 meaning items.

**What passing looks like:** change B's best guess from 8 to 12. The best-guess choice flips to B. That result
depends on its premise, which is what the evaluation requires.
""")

code(r"""
show(change(td453, '(bind risk-b-best (value deaths 8 death))', '(bind risk-b-best (value deaths 12 death))'),
     only=['saved-if-b-best', 'best-guess-choice'])
""")

md(r"""
---
## Problem 9 — the records being evaluated had problems of their own

The pilot's step 1 needed the book, not only the inventory record. Three counts over all 648 records in
inventory v0.6:
""")

code(r"""
problems = json.loads((ROOT / 'learning/reference/inventory/v0.6/PROBLEMS.json').read_text())['problems']
full = [p for p in problems if p.get('account')]
question_is_title = sum(p['account'].get('question') == p['title'] for p in full)
must_compute = [p for p in full if any(c.get('execution_obligation') == 'required_for_supplied_reasoning'
                                        for c in p['account']['conclusions'])]
digit = lambda texts: any(re.search(r'\d', str(t or '')) for t in texts)
no_number = [p for p in must_compute if digit(p['account'].get('givens') or [])
             and not digit(c.get('meaning') for c in p['account']['conclusions'])]
labels = {c.get('execution_obligation') for p in full for c in p['account']['conclusions']}
table(['check', 'count'], [
    ['records whose `question` is word-for-word the title (a stated finding)', f'{question_is_title} of {len(full)}'],
    ['records that must be computed, with numbers in the givens but none in the expected conclusion', f'{len(no_number)} of {len(must_compute)}'],
    ['different labels used for "what execution must do"', len(labels)]])
print('Example, TD-P195 question field:', next(p for p in full if p['id'] == 'TD-P195')['account']['question'])
""")

md(r"""
The new [evaluation protocol v1.0](../../../../EVALUATION.md) responds to these three counts with a
preparation register. In the pilot I rewrote 3 of the 12 records from the book before writing requirements.
""")

md(r"""
---
## Summary: what each problem breaks

| Problem | Seen in | What it breaks in the evaluation |
|---|---|---|
| 1. Names carry the meaning | all 12 (48% → 6% kept) | Back-translation tests English identifiers, not the DSL, unless names are scrambled |
| 2. Matching but copied numbers | TD-P08 | A final-number check passes a disconnected program; only premise deletion catches it |
| 3. Right answer, wrong reason | TD-P195 | A final-label check passes the wrong reasoning and fails the right one |
| 4. Arithmetic changes type | TD-P195, TD-P443 | 1 − p and count differences can't be used again; results get typed in by hand |
| 5. Groups can't choose | TD-P465, TD-P443, DQ-P01 | Reported group findings and joint decisions can't be stated |
| 6. Policy must choose | TD-P327 | "Not necessarily wrong" becomes a choice, which is an invented commitment |
| 7. Rules are copied | TD-P05 | No single rule to inspect or change |
| 8. Assumptions are strings | TD-P453 and all policies | Conclusions don't depend on the assumptions that qualify them |
| 9. Record fields | inventory v0.6 | Questions contain answers; numeric targets missing; results not countable |

Problems 2 and 3 are about **how to check**, and they apply to any representation. Problems 4–8 are
**language gaps** in the frozen DSL v0.2, recorded rather than repaired. Problem 1 is both: it is why the scrambled
translation must be part of the check, and it measures how little meaning the current structure carries on its own.

**Limits of this evidence.** Twelve records, chosen by the inventory's own list plus TD-P195. I (Claude) wrote
the requirements, the programs and the execution check. The translators and judges were separate agents that saw only
their own inputs, but they are the same model family. Details and per-record verdicts are in the
[pilot report](../../../../design/evaluation-pilot/v0.1/PILOT-REPORT.md).
""")

nb = nbf.v4.new_notebook()
nb['cells'] = cells
nb['metadata'] = {'kernelspec': {'display_name': 'SolveIt (GPT-5.6)', 'language': 'python', 'name': 'solveit'},
                  'language_info': {'name': 'python'}}
out = '/home/norman/work/paper-copilot/decision-dsl/learning/notebooks/decision-dsl/evaluation-pilot/02_pilot_problems.ipynb'
nbf.write(nb, out)
print('wrote', out, len(cells), 'cells')
