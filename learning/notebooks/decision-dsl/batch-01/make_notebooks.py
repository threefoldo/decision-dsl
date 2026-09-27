"""Build one notebook per sample of verification batch 01. Run from this folder: python make_notebooks.py

Each notebook: the situation, the DSL program (a %%dsl cell run in Racket), what it concludes, what actually happened,
the evaluation, and what the sample shows. Python cells only load and display; no cell mixes Python and DSL.
"""
import re
from pathlib import Path

import nbformat as nbf

HERE = Path(__file__).resolve().parent
LIBRARY = (HERE.parents[3] / 'lib/representation/search-v0.4/library/everyday-v4.dsl').read_text()
OUTCOMES_JSON = HERE / 'data' / 'outcomes.json'


def library_text(name):
    """The text of one rule, measure or meaning from the library, found by matching parentheses."""
    m = re.search(r'\n  \((?:rule|measure|meaning) \(?' + re.escape(name) + r'[\s)]', LIBRARY)
    i, depth = m.start() + 3, 0
    for j in range(i, len(LIBRARY)):
        depth += {'(': 1, ')': -1}.get(LIBRARY[j], 0)
        if depth == 0:
            return LIBRARY[i:j + 1]


def used_rules(program):
    return re.search(r'\(try ([^)]*)\)', program).group(1).split()


def read_words(program):
    return re.findall(r'\(reads ([\w-]+) as', program)

SETUP = '''
from pathlib import Path
import sys
HERE = next(p for p in (Path.cwd(), *Path.cwd().parents, Path.cwd() / 'learning/notebooks/decision-dsl/batch-01')
            if (p / 'batch-dsl.rkt').is_file())
sys.path.insert(0, str(HERE))
from batch import *
'''

HOWTO = '''
**How this notebook works.** Use the SolveIt (GPT-5.6) kernel and Run All. The cell that starts with `%%dsl` is the
DSL program, written in [grammar v0.4](../../../../lib/representation/search-v0.4/GRAMMAR.md): it contains nothing
else and runs in Racket. A second DSL cell, after the outcome is shown, searches the program's space for what
actually happened. Every other code cell is Python that only
loads data and displays it. The program never sees the outcome. The outcome was extracted from the source data only
after all ten programs were written and their hashes recorded (`FROZEN-BEFORE-OUTCOMES.sha256`). The batch and its
other samples are described in [README.md](README.md).

**Grammar v0.4.** These notebooks were first written in grammar v0.2. After Codex's review
([GRAMMAR-v0.2-REVIEW.md](../../../../design/search-v2.4/GRAMMAR-v0.2-REVIEW.md)) the programs were moved to v0.4
(`programs-v0.4/`): a program now selects library readings by name instead of writing them. v0.4 gives the same
answers as v0.2 on all 100 rule answers of this batch. The frozen originals remain in `programs/`.
'''

KIND_READING = {
    'odd-one-out': """
**Reading the program:**
- `options` lists the objects to choose from. With `predict (each item in ...)`, each listed triplet is one decision
  and its own options.
- Each `thing` describes one object with the same seven everyday features: kind, living, natural, edible, powered,
  size and place. **The program writer authored these features** from common knowledge, before anyone's pick was
  read. They are assumptions, not data from the experiment.
- `group` counts what other people shown the same objects picked, when there is such a group. It counts
  **responses**, and most people saw the triplet twice (see the table above).
- `try` names the library rules, in order:
  - `least-shared-features` counts the features each object shares with the other two (every feature weighted 1)
    and picks the one sharing the fewest;
  - `side-with-the-group` picks what most other people picked.
- `answer-with (first-rule-that-answers)`: the first rule, in that order, that gives a single answer. A tie is
  reported as undecided, not broken by guessing.""",
    'card-decks': """
**Reading the program:**
- `options` lists the four decks.
- `events` reads this participant's draws from the batch data file, sorted by `trial`. The file holds all 30
  draws; when predicting trial *t*, the rules see only the draws before *t*.
- `reads big-loss as (more-than-k-times-the-usual-win 2)` selects one of the library's readings of the vague "big
  loss", and sets its k to 2: a loss more than twice what that deck usually pays. A program may only select a
  reading from the library and give it literal values; it cannot write one.
- `try` names three library rules: stay after a gain and switch after a loss; the best average so far; avoid decks
  that have given a big loss.
- `answer-with (the-rule-that-best-replays trials 11 to 20)` picks the rule that best reproduces trials 11–20,
  before any hidden trial is looked at.
- `predict (each trial from 21 to 30)` names the hidden trials.""",
    'presidential-vote': """
**Reading the program:**
- `person` is the respondent's profile, as recorded.
- Each `group` says how people like this respondent voted. `by` lists what defines the group. The respondent is
  always left out of these figures.
- `reads most-people-like-me as (at-least-n-people-and-a-majority 30 0.5)` selects a library reading of the vague
  "most people like me", with the program's values: a group of at least 30 people in which one option has more than
  half.
- `try side-with-the-group` names the library rule.
- `answer-with (most-detailed-group-first reporting conflicts)`: groups defined by the most fields answer first. If
  two of them disagree, the answer is a **conflict**, not whichever was listed first.""",
    'financial-satisfaction': """
**Reading the program:**
- `options` lists the three answers, from most to least satisfied.
- `person` is the respondent's profile. `financial-situation-lately` is their answer to another question: whether
  their finances got better, worse or stayed the same.
- `population` gives the middle income bracket and all brackets in order.
- `group` says how people in the same income bracket answered. It uses 2022 and 2024 respondents, so this 2021
  respondent is not among them. They answered one to three years **after** this respondent, so the group describes
  the bracket at a later time, not this respondent's contemporaries.
- `try` names three library rules, the most specific first: compare with one's own past; compare income with the
  middle; side with the group.
- `answer-with (first-rule-that-answers)` treats that order as a stated priority.""",
    'self-description': """
**Reading the program:**
- `options on-scale` is the rating scale. Only 1, 3 and 5 have labels.
- Each `thing` is a statement. A rated one has its `rating`. A hidden one names its `relation` (`opposite-of` or
  `same-meaning-as`) and its `partner`, a statement the person did rate. The relation is a **hypothesis** taken from
  the IPIP scoring keys, not something the respondent said. Both relations are declared, with that source, in the
  library.
- Each `check` is a pair of opposite statements the person rated. It tests whether this person's ratings follow the
  meanings.
- Each `group` is how respondents from the same country rated one hidden statement (`about`). This respondent is
  left out.
- `try` names two library rules: `use-the-related-statement` (mirror an opposite, copy a same-meaning rating) and
  `side-with-the-group`.
- `answer-with (if (applies answers-follow-meanings) ...)` trusts the related statements only if the person answered
  at least 3 of the 4 check pairs as opposites. That threshold is a library meaning a program may re-read.""",
}

SAMPLES = {
    '01': dict(kind='odd-one-out', title='Odd one out: squirrel, mulch, calculator',
               result='The program picked the **calculator**. Participant 6026 picked the **calculator**, and so did '
                      '53 of the 61 responses from other people shown these three objects. Those 61 responses come from '
                      '38 people; counting each person\'s first response, 33 of 38 picked the calculator.',
               lesson='''
- **Both rules reach the same answer, for a visible reason.** The calculator is the only powered object, the only
  object that is not natural, and the only one found in an office. Counted against the other two, it shares 4 feature
  values; the squirrel and the mulch share 6 each.
- **This is an easy case.** 87% of the other people agree (33 of 38), so a match here shows the program can express the reasoning;
  it is weak evidence that the reasoning is right. Sample 03 tests triplets nobody else saw.'''),
    '02': dict(kind='odd-one-out', title='Odd one out: possum, stamp, sweeper',
               result='The program picked the **possum**. Participant 7039 picked the **possum**, and so did 53 of the '
                      '67 responses from other people shown these three objects. Those 67 responses come from 42 '
                      'people; counting each person\'s first response, 32 of 42 picked the possum.',
               lesson='''
- **Again both rules agree.** The possum is the only living, natural, outdoor object. The stamp and the sweeper share
  four feature values: not living, not natural, not edible, not powered.
- **Also an easy case:** 76% of the other people agree (32 of 42). Like sample 01, it shows the program can state the reasoning, not
  that the feature list is right.'''),
    '03': dict(kind='odd-one-out', title='Odd one out: five triplets nobody else saw',
               result='The program matched **1 of 5** picks (avocado). Two answers were ties that include the actual '
                      'pick (crossbow, stamp). Two were misses: it picked railing where the participant picked croissant, '
                      'and barbed wire where the participant picked headset.',
               lesson='''
- **Equal weight on every feature is too coarse.**
  - *Railing, croissant, hourglass:* the participant picked the croissant, the only thing you can eat. The rule
    counted "edible" no more than size or place, and picked the railing, which differs on size and place.
  - *Barbed wire, headset, duster:* the participant picked the headset, the only powered object. The rule picked the
    barbed wire, which is large and outdoors.
- **Ties are honest.** In two trials the seven features could not separate two objects, and the program says so
  instead of guessing.
- **What to change is a library question.** One salient difference (food versus objects, powered versus not) seems
  to decide these picks more than a count of all differences. Changing the weights now would fit these five answers.
  A different rule, written first and then tested on new triplets, belongs in batch 2.'''),
    '04': dict(kind='card-decks', title='Card decks: participant 84, trials 21–30',
               result='The program predicted **8 of 10** choices. But simply repeating the previous choice predicts '
                      '**9 of 10**: this participant stayed with deck M from trial 22 to trial 30.',
               lesson='''
- **The program did not beat the simplest baseline.** "Repeat the previous choice" got 9 of 10, the program 8 of 10.
- **The misses show what the rules lack.**
  - At trial 22 the participant moved from deck Q to deck M, although Q had just paid 50.
  - At trial 22, deck M then cost a net 1,150. The participant stayed with M anyway for all eight remaining trials,
    the opposite of "switch after a loss". The program predicted a switch at trial 23.
- **The rule choice was weak from the start.** The best rule replayed only 3 of trials 11–20, no better than
  repeating the previous choice would have. The library has no rule for simply keeping to a deck. That rule is a
  candidate for batch 2, to be written and fixed before new trials are read.'''),
    '05': dict(kind='card-decks', title='Card decks: participant 362, trials 21–30',
               result='The program predicted **6 of 10** choices. Repeating the previous choice predicts 5 of 10, and a '
                      'random deck 2.5 on average.',
               lesson='''
- **The program beats both baselines, narrowly.**
- **The four misses have one pattern: switching after a gain.** At trials 22, 23, 25 and 27 the participant left a deck
  that had just paid a net gain (55, 100, 45 and 40). "Stay after a gain" predicts staying every time. This looks like
  exploring the other decks, which none of the three library rules describes.
- **A group reading gives nothing here.** About half of the other 409 players chose a high-paying deck at each of
  these trials.'''),
    '06': dict(kind='presidential-vote', title='2020 vote: a 36-year-old man in the South, $60,000–74,999',
               result='The program answered **Trump**; the respondent reported voting for **Trump**. The most specific '
                      'group (the same region and income, 58 people) voted 53% Trump.',
               lesson='''
- **The specific group mattered.** The broader groups, the whole South (806 people) and all voters that year (2,127),
  voted mostly Biden. Reading "people like me" at the most specific level reached the right answer; the general
  levels would not have.
- **The margin is small.** 53% in a group of 58 is close to even. A match is consistent with the rule, but one
  respondent cannot show the rule is reliable.'''),
    '07': dict(kind='presidential-vote', title='2020 vote: a 50-year-old woman in the South, $50,000–59,999',
               result='The program reports a **conflict**: the same region and income (67 people) voted 54% Biden, '
                      'Southern Protestants (485 people) voted 54% Trump. The respondent reported voting for **Trump**. '
                      'Under the first version of this program the listing order decided, and it answered Biden: a miss.',
               lesson='''
- **Two equally specific groups disagree.** "Same region and income" and "same region and religion" are both defined
  by two fields. Grammar v0.1 reports that instead of letting the listing order decide. The first version of this
  program listed income first, so it answered Biden, and missed.
- **This change was made after seeing this sample's miss.** So it counts for nothing here. It has to prove itself on
  new samples, where a conflict should be reported only when groups really disagree.
- **Choosing between the groups needs something the program does not have:** a stated reason, or another fact about
  the respondent that makes one group the better description.'''),
    '08': dict(kind='financial-satisfaction', title='Financial satisfaction: R01 case P0010',
               result='The program answered **pretty well satisfied**; the respondent said **more or less satisfied**. '
                      'The other two rules, and the answer most common in the same income bracket (52%), would have '
                      'been right.',
               lesson='''
- **The most specific rule was the wrong one here.** The respondent said their finances got better lately.
  `compare-with-own-past` therefore moved one step above the group's usual answer, to "pretty well". The respondent
  stayed at "more or less".
- **What this case does not show.** One answer cannot show that "better lately" failed to raise this person's
  satisfaction: we do not know what they would have answered without the improvement. It shows only that the
  rule's one step up did not match. The step is taken from the group's usual answer, and that group answered in
  2022 and 2024, after this 2021 response.
- **A path to the actual answer exists**: income one bracket above the middle, or the most common answer in the
  bracket. The ordering "most specific first" is what chose the miss.'''),
    '09': dict(kind='self-description', title='Self-description: a respondent from Singapore',
               result='The program matched **2 of 5** hidden ratings. The respondent passed 3 of 4 opposite-pair checks, '
                      'so the program used the related statements.',
               lesson='''
- **Some answers do not follow the assumed relation.** The respondent rated "I am interested in people" 5 (agree),
  and the hidden statement "I am not really interested in others" 4, the unlabelled step next to agree. Reading the
  two as opposites predicts 1. That reading is a hypothesis from the IPIP scoring keys; this respondent may not read
  the two statements as opposites.
- **The check pairs did not catch it.** Three of the four checks passed. The respondent also spent 104 seconds on all
  50 statements, about 2 seconds each.
- **The group rule does no better:** 1 of 5 exact, the same as always answering "neutral".
- **Answer speed is recorded but unused.** How it could qualify "answers follow the meaning" is a question for the
  library, not a correction to make on this respondent.'''),
    '10': dict(kind='self-description', title='Self-description: a respondent from the US',
               result='The program matched **2 of 5** hidden ratings, and 2 more were off by one point. The respondent '
                      'passed only 2 of 4 opposite-pair checks, so the program sided with the group. The related '
                      'statements would have matched 3 of 5.',
               lesson='''
- **The fallback chose the weaker rule.** Failing two checks moved the program to the group rule (2 exact). Using the
  related statements would have given 3 exact, including "I often feel blue" = 5, which mirrors "I seldom feel blue"
  = 1.
- **The check threshold is a design choice this case questions.** "At least 3 of 4" was fixed before any outcome.
  Whether 2 of 4 should still trust the meanings needs more respondents, not a change made after seeing this one.'''),
}


def build(n, s):
    cells = []
    md = lambda t: cells.append(nbf.v4.new_markdown_cell(t.strip()))
    code = lambda t: cells.append(nbf.v4.new_code_cell(t.strip()))
    md(f'# Sample {n} · {s["title"]}\n\n**Verification batch 01 · Foundation v2.4 · grammar v0.4 · 2026-09-27**\n\n**The result.** '
       f'{s["result"]}')
    md(HOWTO)
    code(SETUP)
    md('## 1. The situation\n\nEverything below is from the source data, as the program may see it.')
    code(f"show_context('{n}')")
    program = (HERE / 'programs-v0.4' / f'{n}.dsl').read_text().strip()
    md('## 2. The DSL program\n\n' + KIND_READING[s['kind']].strip())
    code('%%dsl result\n' + program)
    md('**The library rules it tries**, from `everyday-v4`, and the readings it selects. They are written in the same '
       'language, each with its source; the interpreter has no code for any of them.\n\n```racket\n'
       + '\n\n'.join(library_text(r) for r in used_rules(program) + read_words(program)) + '\n```')
    md('## 3. What the program concludes\n\nEach rule gives its own answer, with what it computed on the way; the '
       'program\'s answer policy then decides.')
    code('show_conclusions(result)')
    md('## 4. What actually happened\n\nThe recorded answer, from the source data.')
    code(f"show_outcome('{n}')")
    md('## 5. Evaluation\n\nThe program\'s answer against the actual one, which rules would have reached it, and '
       'simple baselines.')
    code(f"evaluate('{n}', result)")
    import batch
    observed = ' '.join(str(x) for x in batch.outcome(n))
    name = re.match(r'\(decision ([^\s()]+)', program).group(1)
    md('## 6. Searching for what happened\n\nNow that the outcome is known, the search runs every candidate in the '
       'program\'s space: each rule it tries, with each group and each reading it may use, most specific first. It '
       'reports which candidates reach the actual answer, and which options no candidate can reach.\n\n'
       '- Each candidate is either **the prediction\'s rule** or an **alternative hypothesis**. A path found only by an '
       'alternative shows that the library and the evidence can produce the choice, not that the program predicted it.\n'
       '- Each decision ends as **explained** (some candidate reaches it), **unresolved** (none of the evaluated '
       'candidates reaches it, and some could not be evaluated for missing evidence) or **no path** (every candidate '
       'was evaluated and none reaches it).\n\n'
       'The search explains after the fact; the prediction above was made without the outcome.')
    code(f'%%dsl search\n(explain {name} (observed {observed}))')
    code('show_search(search)')
    md('## 7. What this sample shows\n' + s['lesson'])
    nb = nbf.v4.new_notebook()
    nb['cells'] = cells
    nb['metadata'] = {'kernelspec': {'display_name': 'SolveIt (GPT-5.6)', 'language': 'python', 'name': 'solveit'},
                      'language_info': {'name': 'python'}}
    name = f'{n}_{s["title"].split(":")[0].lower().replace(" ", "-")}.ipynb'
    nbf.write(nb, HERE / name)
    return name


if __name__ == '__main__':
    for n, s in SAMPLES.items():
        print('wrote', build(n, s))
