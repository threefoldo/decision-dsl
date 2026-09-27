"""Build one notebook per sample of verification batch 02. Run from this folder, after outcomes: python make_notebooks.py

Same layout as batch 01: the situation, the DSL program (a %%dsl cell run in Racket), what it concludes, what
actually happened, the evaluation against the comparisons fixed in BATCH-02.md, the search, and what the sample
shows. Python cells only load and display; no cell mixes Python and DSL.
"""
import importlib.util
import re
from pathlib import Path

import nbformat as nbf

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('make01', HERE.parent / 'batch-01' / 'make_notebooks.py')
m1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m1)            # library_text, used_rules, read_words (library everyday-v4)

SETUP = '''
from pathlib import Path
import sys
HERE = next(p for p in (Path.cwd(), *Path.cwd().parents, Path.cwd() / 'learning/notebooks/decision-dsl/batch-02')
            if (p / 'write_programs.py').is_file())
sys.path.insert(0, str(HERE))
from batch import *
'''

HOWTO = '''
**How this notebook works.** Use the SolveIt (GPT-5.6) kernel and Run All. The cell that starts with `%%dsl` is the
DSL program, in [grammar v0.4](../../../../lib/representation/search-v0.4/GRAMMAR.md): it contains nothing else and
runs in Racket. Every other code cell is Python that only loads data and displays it.

**Order of work.** The samples were drawn by rules fixed in
[BATCH-02.md](../../../../design/validation/BATCH-02.md) before any draw. The programs were written, run and hashed
(`FROZEN-BEFORE-OUTCOMES.sha256`, after the pre-outcome amendment recorded there). Only then were the outcomes
extracted, after the hashes were checked. The program never sees the outcome; the search cell, after the outcome, does.
'''

KIND_READING = {
    'odd-one-out': """
**Reading the program:**
- Each `thing` describes one object with seven everyday features. **The program writer authored these features**
  before any pick was read (hashed in `FEATURES-FIXED-BEFORE-PICKS.sha256`). They are assumptions, not data.
- `group`, when present, is what the other people shown the same objects picked, each person's first response once.
- `try` names the library rules, in order:
  - `odd-on-a-salient-feature`, written after batch 01: if exactly one object differs from the other two on a
    salient feature (edible, then living, then powered), it is the odd one out;
  - `least-shared-features` counts every feature equally and picks the object sharing the fewest;
  - `side-with-the-group` picks what most other people picked.
- `answer-with (first-rule-that-answers)`: the first rule, in that order, that gives a single answer.""",
    'card-decks': """
**Reading the program:**
- `events` reads this participant's draws from the data file, sorted by `trial`. The file holds all 30 draws; when
  predicting trial *t*, the rules see only the draws before *t*.
- `reads big-loss as (more-than-k-times-the-usual-win 2)` selects a library reading of "big loss": a loss more than
  twice what that deck usually pays.
- `try` names five library rules. Two were written after batch 01: `keep-to-the-same-deck` and
  `try-the-least-tried-deck`. `keep-to-the-same-deck` is the same as the baseline "repeat the previous choice".
- `answer-with (the-rule-that-best-replays trials 11 to 20)` picks the rule that best reproduces trials 11–20. A tie
  goes to the rule listed first in `try`, and the note names the tie.""",
    'presidential-vote': """
**Reading the program:**
- Each `group` says how people like this respondent voted; `by` lists what defines it. The respondent is left out.
- `reads most-people-like-me as (at-least-n-people-and-a-majority 30 0.5)`: a group counts when it has at least
  30 people and one option has more than half.
- `answer-with (most-detailed-group-first reporting conflicts)`: groups defined by the most fields answer first; if
  two of them disagree, the answer is a **conflict**. This policy was adopted after batch-01 sample 07.""",
    'financial-satisfaction': """
**Reading the program:**
- `financial-situation-lately` is the respondent's answer to another question: finances better, worse or the same.
- `group` is the same income bracket in 2022 and 2024, surveyed after this 2021 respondent.
- `try` names three rules, most specific first: compare with one's own past; compare income with the middle; side
  with the group. `first-rule-that-answers` treats that order as a priority. It chose the wrong rule in batch 01.""",
    'self-description': """
**Reading the program:**
- A hidden statement names its `relation` to a statement the person rated. The relation is a **hypothesis** from the
  IPIP scoring keys, not something the respondent said.
- Each `check` is a pair of statements keyed as opposites that the person rated.
- `answer-with (if (applies answers-follow-meanings) ...)`: use the related statements only if at least 3 of the 4
  check pairs were answered as opposites (within one scale step of mirror images); otherwise side with the group.""",
    'donation': """
**Reading the program:**
- `person` holds the stated amount and the **commitment code**: `firm`, `tentative` or `refused`. It was read from the
  persuadee's own messages, without the donation field, using the scheme fixed in BATCH-02.md, and it quotes the
  message it rests on (`commitment-words`).
- `try` names two rules: `keep-a-stated-promise` (written for batch 02: firm means donate, refused means nothing,
  tentative decides nothing) and `side-with-the-group`.
- The option set is *donate-as-said* against *give-nothing*.""",
}

SAMPLES = {
    '01': dict(kind='odd-one-out', title='Odd one out: snowman, ottoman, remote control',
               result='The program picked the **remote control**; participant 6499 picked the **snowman**, as did 34 of '
                      'the 36 other people. A miss, by the new rule.',
               lesson='''
- **The new rule answered first, and was wrong.** The remote control is the only powered object, so
  `odd-on-a-salient-feature` picked it. Nearly everyone picked the snowman, which in the program's features is
  the only large object and the only one found outdoors.
- **The group was right, and the order of `try` put it last.** That order was fixed before the draw. The search
  finds the snowman only through `side-with-the-group`, an alternative hypothesis.
- **"Powered" was the program writer's choice of salient feature.** On this triplet, 34 of 36 people picked
  something else. One triplet cannot rank the features, but it shows the fixed order edible, living, powered is not
  what 34 of 36 people used.'''),
    '02': dict(kind='odd-one-out', title='Odd one out: pinball, bok choy, fire',
               result='The program picked **bok choy**; participant 6206 picked **bok choy**, as did 29 of the 41 other '
                      'people. A match, by the new rule.',
               lesson='''
- **The new rule matched, for a stated reason:** bok choy is the only edible object.
- **The old rule would have missed.** `least-shared-features` picked the pinball machine, which differs on more
  features: powered, large, found in an arcade.
- **An easier case than it looks?** 71% of other people agree, so a match is expected from the group alone.'''),
    '03': dict(kind='odd-one-out', title='Odd one out: five triplets nobody else saw',
               result='The program matched **4 of 5** picks. The old rule, `least-shared-features`, would have matched 3.',
               lesson='''
- **The salient-feature rule did better on triplets with no group:** 4 of 5, against 3 of 5 for counting features.
  In batch 01 the counting rule matched 1 of 5 on this kind of sample.
- **The miss:** *drum, strawberry, bear*. The rule picked the strawberry (the only edible thing); the participant
  picked the drum, the only manufactured object. The search finds **no path**: no candidate gives the drum.
- **Five triplets from one person is small.** The gain from 3 to 4 is one triplet.'''),
    '04': dict(kind='card-decks', title='Card decks: participant 225, trials 21–30',
               result='The program predicted **5 of 10**. Repeating the previous choice predicts **6 of 10**. The '
                      'program is below the simplest baseline again, as with batch-01 participant 84.',
               lesson='''
- **A replay tie was broken the wrong way.** `stay-after-a-gain-switch-after-a-loss` and `keep-to-the-same-deck`
  each replayed 6 of trials 11–20. The order of `try` picked the first. `keep-to-the-same-deck` would have scored
  6 of 10, the baseline.
- **This participant stayed with deck P after a large loss.** At trial 26, after a net loss of 1,150 on P, the
  program predicted a switch; the participant drew P again. The same pattern as batch-01 participant 84.
- **Short visits to Y.** At trials 24 and 29 the participant moved to Y after gains on P. Only the best-average rules
  reach Y there, as alternative hypotheses. The returns to P at trials 25 and 30 have **no path**: no rule gives P.'''),
    '05': dict(kind='card-decks', title='Card decks: participant 35, trials 21–30',
               result='The program predicted **9 of 10**. Repeating the previous choice also predicts 9 of 10.',
               lesson='''
- **The replay chose `keep-to-the-same-deck`** (10 of 10 on trials 11–20), which is the baseline rule. Matching the
  baseline is therefore expected, not a gain.
- **The one miss is the switch from Q to I at trial 24.** No rule predicted it from the draws before.
- **What the card samples show together:** in batch 01 and 02, three of four participants stayed with a deck more
  than the win/loss rules predict. A rule set that includes "keep to the same deck" ties the baseline; none has beaten
  it.'''),
    '06': dict(kind='presidential-vote', title='2020 vote: a 31-year-old woman in the Midwest, no religion',
               result='The program answered **Biden**; the respondent reported voting for **Biden**.',
               lesson='''
- **The most detailed group with a clear majority decided.** "Same region and income" (46 people) split 50% Biden,
  which is not more than half, so it gave no answer. "Same region and religion" (118 people, no religion) voted 71%
  Biden.
- **The conflict policy was not tested.** No two equally detailed groups disagreed. The rule it replaced (listing
  order) would have given the same answer here.'''),
    '07': dict(kind='presidential-vote', title='2020 vote: a 25-year-old woman in the South, no religion',
               result='The program answered **Biden**; the respondent reported voting for **Biden**.',
               lesson='''
- **Again decided by region and religion** (168 people, 73% Biden). "Same region and income" had only 18 people,
  below the 30 the program's reading of "people like me" requires, so it gave no answer. Its 78% Biden agreed anyway.
- **The conflict policy was not tested here either.** Both vote samples were easy: every group but "same region and
  income" in 06 had a Biden majority.'''),
    '08': dict(kind='financial-satisfaction', title='Financial satisfaction: R01 case P0036',
               result='The program answered **pretty well satisfied**; the respondent said **pretty well satisfied**.',
               lesson='''
- **All three rules agree**: the group's usual answer (56% pretty well), income far above the middle
  (\\$170,000 or over), and the respondent's own past. The order of rules could not matter here.
- **So this case does not test the batch-01 finding** that "most specific rule first" can pick the wrong rule. It
  neither repeats nor refutes it.'''),
    '09': dict(kind='self-description', title='Self-description: a respondent from Australia',
               result='The program matched **3 of 5** hidden ratings. The two misses were off by 3 points each.',
               lesson='''
- **The respondent passed the check, and two opposite pairs still failed.** They rated "I don't like to draw
  attention to myself" 4 and "I don't mind being the center of attention" 5: agreeing with both. They rated "I seldom
  feel blue" 2 and "I often feel blue" 1: disagreeing with both.
- **The three matches are the pairs the respondent did answer as opposites** (or the same-meaning pair).
- **The group rule did worse:** 1 of 5.
- **The check pairs cannot see which pairs a person will treat as opposites.** Passing 3 of 4 checks says little about
  the next pair. The relation is the IPIP key's hypothesis; this respondent did not share it on two of five.'''),
    '10': dict(kind='self-description', title='Self-description: a respondent from Canada',
               result='The program matched **3 of 5** hidden ratings; the two misses were off by one point.',
               lesson='''
- **The related statements worked here:** 3 exact and 2 within one point. The misses were neutral answers (3) where
  the mirror gave 4 and 2.
- **The group rule:** 1 of 5 exact.
- **The batch-01 question (does a failed check send the program to the weaker rule?) did not arise.** Both batch-02
  respondents passed the check.'''),
    '11': dict(kind='donation', title='Donation: stated $0.10, coded firm',
               result='The program answered **donate as said**; the persuadee **gave nothing**. The group majority (61% '
                      'of those who stated the same amount donated) would also have missed.',
               lesson='''
- **A firm-sounding promise was not kept.** The code rests on "I'm going to donate half .10 - So i Can feed a child
  for a day". Two turns later the persuadee changed the amount: "I'm not doing half I'm doing a third." They donated
  nothing.
- **The search finds no path.** No rule in the library gives *give-nothing* to a firm commitment. Explaining this
  choice needs a rule the library lacks, for example one about amounts changed during the conversation. Writing it now
  would fit this one case.
- **The coding scheme did not anticipate a revised amount.** Whether "firm, then revised" should count as tentative
  is a question for the scheme, to be fixed before the next batch.'''),
    '12': dict(kind='donation', title='Donation: stated $0.15, coded firm',
               result='The program answered **donate as said**; the persuadee **donated $0.15**.',
               lesson='''
- **The promise was kept:** "I will agree to donate $0.15 then."
- **The group agreed:** 73% of the 11 who stated the same amount donated. A match was likely either way.
- **Donation, both samples:** `keep-a-stated-promise` matched 1 of 2, the same as the group majority. Among the 198
  persuadees who stated an intention, 57% donated. Two samples cannot show whether the words add anything to that
  rate.'''),
}


def build(n, s):
    cells = []
    md = lambda t: cells.append(nbf.v4.new_markdown_cell(t.strip()))
    code = lambda t: cells.append(nbf.v4.new_code_cell(t.strip()))
    md(f'# Sample {n} · {s["title"]}\n\n**Verification batch 02 · Foundation v2.4 · grammar v0.4 · 2026-09-27**\n\n'
       f'**The result.** {s["result"]}')
    md(HOWTO)
    code(SETUP)
    md('## 1. The situation\n\nEverything below is from the source data, as the program may see it.')
    code(f"show_context('{n}')")
    program = (HERE / 'programs' / f'{n}.dsl').read_text().strip()
    md('## 2. The DSL program\n\n' + KIND_READING[s['kind']].strip())
    code('%%dsl result\n' + program)
    md('**The library rules it tries**, from `everyday-v4`, and the readings it selects, each with its source; the '
       'interpreter has no code for any of them.\n\n```racket\n'
       + '\n\n'.join(m1.library_text(r) for r in m1.used_rules(program) + m1.read_words(program)) + '\n```')
    md('## 3. What the program concludes\n\nEach rule gives its own answer, with what it computed; the answer policy '
       'then decides.')
    code('show_conclusions(result)')
    md('## 4. What actually happened\n\nThe recorded answer, extracted after the programs were frozen.')
    code(f"show_outcome('{n}')")
    md('## 5. Evaluation\n\nThe program\'s answer against the actual one, and the comparisons fixed in BATCH-02.md.')
    code(f"evaluate('{n}', result)")
    import batch
    observed = ' '.join(str(x).replace(' ', '-') for x in batch.outcome(n))
    name = re.match(r'\(decision ([^\s()]+)', program).group(1)
    md('## 6. Searching for what happened\n\nNow that the outcome is known, the search runs every candidate in the '
       'program\'s space and reports which reach the actual answer.\n\n'
       '- **The prediction\'s rule** or an **alternative hypothesis**: a path found only by an alternative shows the '
       'library and evidence can produce the choice, not that the program predicted it.\n'
       '- Each decision ends **explained**, **unresolved** (some candidates lacked evidence) or **no path**.')
    code(f'%%dsl search\n(explain {name} (observed {observed}))')
    code('show_search(search)')
    md('## 7. What this sample shows\n' + s['lesson'])
    nb = nbf.v4.new_notebook()
    nb['cells'] = cells
    nb['metadata'] = {'kernelspec': {'display_name': 'SolveIt (GPT-5.6)', 'language': 'python', 'name': 'solveit'},
                      'language_info': {'name': 'python'}}
    fname = f'{n}_{s["title"].split(":")[0].lower().replace(" ", "-")}.ipynb'
    nbf.write(nb, HERE / fname)
    return fname


if __name__ == '__main__':
    for n, s in SAMPLES.items():
        print('wrote', build(n, s))
