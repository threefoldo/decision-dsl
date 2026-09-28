"""Build the search-v0.4 tutorial: eight lessons and questions.json. Run from this folder: python make_tutorial.py

Every DSL cell is pure DSL, run in Racket by `%%dsl`. Python cells only display. Every number in the text was
checked against the interpreter's output before it was written; executing the notebooks shows the same outputs.
"""
import json
import re
from pathlib import Path

import nbformat as nbf

HERE = Path(__file__).resolve().parent
LIBRARY = (HERE.parents[3] / 'lib/representation/search-v0.4/library/everyday-v4.dsl').read_text()
CAR = re.sub(r'^;.*\n', '', (HERE.parents[3] / 'lib/representation/search-v0.4/examples/cheap-car.dsl').read_text(), flags=re.M).strip()


def library_text(name):
    m = re.search(r'\n  \((?:rule|measure|meaning|relation) \(?' + re.escape(name) + r'[\s)]', LIBRARY)
    i, depth = m.start() + 3, 0
    for j in range(i, len(LIBRARY)):
        depth += {'(': 1, ')': -1}.get(LIBRARY[j], 0)
        if depth == 0:
            return LIBRARY[i:j + 1]


def q(text, options, answer, feedback):
    return dict(text=text, options=options, answer=answer, feedback=feedback)


# ---------------------------------------------------------------- programs

APPLE = '''(decision odd-one-out
  (uses everyday-v4)
  (asks "Which object is the least similar to the other two?")
  (options apple pear hammer)
  (thing apple  (kind fruit) (living no) (natural yes) (edible yes) (powered no) (size small) (place kitchen))
  (thing pear   (kind fruit) (living no) (natural yes) (edible yes) (powered no) (size small) (place kitchen))
  (thing hammer (kind tool)  (living no) (natural no)  (edible no)  (powered no) (size small) (place garage))
  (try least-shared-features)
  (answer-with (first-rule-that-answers))
  (predict once))'''

SNOWMAN = '''(decision odd-one-out
  (uses everyday-v4)
  (asks "Which object is the least similar to the other two?")
  (options snowman ottoman remote-control)
  (thing ottoman        (kind furniture) (living no) (natural no) (edible no) (powered no)  (size medium) (place home))
  (thing remote-control (kind device)    (living no) (natural no) (edible no) (powered yes) (size small)  (place home))
  (thing snowman        (kind figure)    (living no) (natural no) (edible no) (powered no)  (size large)  (place outdoors))
  (group "the other 36 people shown the same three objects"
    (picked snowman 34) (picked ottoman 0) (picked remote-control 2))
  (try odd-on-a-salient-feature
       least-shared-features
       side-with-the-group)
  (answer-with (first-rule-that-answers))
  (predict once))'''

OWN_ONLY = CAR.replace('(reads cheap as own-budget group-typical-price population-typical-price)', '(reads cheap as own-budget)')

SATISFACTION = '''(decision financial-satisfaction
  (uses everyday-v4)
  (asks "Are you pretty well satisfied with your present financial situation, more or less satisfied, or not satisfied at all?")
  (options pretty-well-satisfied more-or-less-satisfied not-satisfied-at-all)
  (person (income "$40,000 to $49,999"))
  (population (median-income "$60,000 to $74,999")
              (income-brackets-in-order "$30,000 to $39,999" "$40,000 to $49,999" "$50,000 to $59,999"
                                        "$60,000 to $74,999" "$75,000 to $89,999" "$90,000 to $109,999"))
  (group "same income bracket" (people 500)
    (share pretty-well-satisfied 0.2) (share more-or-less-satisfied 0.45) (share not-satisfied-at-all 0.35))
  (try compare-with-own-past
       compare-income-with-the-middle
       side-with-the-group)
  (answer-with (first-rule-that-answers))
  (predict once))'''

CARDS = '''(decision card-decks
  (uses everyday-v4)
  (asks "Which deck do you draw the next card from?")
  (options A B C D)
  (events from "data/cards.json" under trials ordered-by trial choice-in deck)
  (reads big-loss as (more-than-k-times-the-usual-win 2))
  (try stay-after-a-gain-switch-after-a-loss
       avoid-decks-with-a-big-loss
       keep-to-the-same-deck)
  (answer-with (the-rule-that-best-replays trials 5 to 10))
  (predict (each trial from 11 to 14)))'''

SELF = '''(decision self-description
  (uses everyday-v4)
  (asks "How well does each statement describe you?")
  (options on-scale (1 disagree) (2 unlabeled) (3 neutral) (4 unlabeled) (5 agree))
  (thing "I am the life of the party." (rating 4))
  (thing "I keep in the background." (rating 2))
  (thing "I get stressed out easily." (rating 2))
  (thing "I am relaxed most of the time." (rating 5))
  (thing "I sympathize with others' feelings." (rating 5))
  (thing "I feel little concern for others." (rating 1))
  (thing "I am quick to understand things." (rating 4))
  (thing "I have difficulty understanding abstract ideas." (rating 4))
  (thing "I seldom feel blue." (rating 5))
  (check "I am the life of the party." opposite-of "I keep in the background.")
  (check "I get stressed out easily." opposite-of "I am relaxed most of the time.")
  (check "I sympathize with others' feelings." opposite-of "I feel little concern for others.")
  (check "I am quick to understand things." opposite-of "I have difficulty understanding abstract ideas.")
  (thing "I often feel blue." (relation opposite-of) (partner "I seldom feel blue."))
  (group "respondents from the same country" (about "I often feel blue.") (people 800)
    (share 1 0.15) (share 2 0.3) (share 3 0.2) (share 4 0.25) (share 5 0.1))
  (try use-the-related-statement
       side-with-the-group)
  (answer-with (if (applies answers-follow-meanings) use-the-related-statement side-with-the-group))
  (predict (each item in "I often feel blue.")))'''

UNEVEN = '''(decision how-often
  (uses everyday-v4)
  (asks "How often do you feel blue?")
  (options on-scale (0 never) (1 rarely) (3 sometimes) (7 often))
  (thing "I feel cheerful." (rating 1))
  (thing "I feel blue." (relation opposite-of) (partner "I feel cheerful."))
  (try use-the-related-statement)
  (answer-with (first-rule-that-answers))
  (predict (each item in "I feel blue.")))'''

VOTE = '''(decision presidential-vote
  (uses everyday-v4)
  (asks "In 2020, did you vote for Biden, Trump, or someone else?")
  (options biden trump other-candidate)
  (person (region south) (income "$50,000 to $59,999") (religion protestant))
  (group "same region and income" (by region income) (people 67)
    (share biden 0.54) (share trump 0.43) (share other-candidate 0.03))
  (group "same region and religion" (by region religion) (people 485)
    (share biden 0.44) (share trump 0.54) (share other-candidate 0.02))
  (group "same region" (by region) (people 806)
    (share biden 0.53) (share trump 0.44) (share other-candidate 0.03))
  (reads most-people-like-me as (at-least-n-people-and-a-majority 30 0.5))
  (try side-with-the-group)
  (answer-with (most-detailed-group-first reporting conflicts))
  (predict once))'''

# ---------------------------------------------------------------- lessons

LESSONS = [
dict(id='01', file='01_facts_and_a_rule', title='A program states facts; a library rule decides',
     learn='Read a program\'s facts, find the rule it uses in the library, and follow the rule\'s arithmetic to the answer.',
     question='Which of apple, pear and hammer is the odd one out, and where does the reasoning live?',
     situation='''
Three objects: an apple, a pear and a hammer. Each is described by the same seven features: kind, living, natural,
edible, powered, size and place.

| | kind | living | natural | edible | powered | size | place |
|---|---|---|---|---|---|---|---|
| apple | fruit | no | yes | yes | no | small | kitchen |
| pear | fruit | no | yes | yes | no | small | kitchen |
| hammer | tool | no | no | no | no | small | garage |

The apple and the pear agree on all 7 features. The hammer agrees with each of them on 3: living, powered and
size.''',
     idea='''
The program holds only **facts** (the options and the three `thing` clauses) and **choices** (which rule to try, how
to settle on an answer). The rule itself, `least-shared-features`, is written in the library `everyday-v4`, in the
same language, with a source. The interpreter contains no rule. It reads the rule and applies it to the facts.

`least-shared-features` scores each object by how many feature values it shares with the other two, and picks the
lowest score.''',
     library=['least-shared-features', 'features-in-common', 'weight'],
     program=APPLE,
     forms=[('`(options …)`', 'The answers the program may give. Any rule result outside them is reported as invalid.'),
            ('`(thing NAME (FIELD VALUE) …)`', 'Facts about one object. Rules read them with `(the FIELD of NAME)`.'),
            ('`(uses everyday-v4)`', 'The library the rules come from.'),
            ('`(try RULE …)`', 'Which library rules to apply, in order.'),
            ('`(answer-with (first-rule-that-answers))`', 'The answer is the first rule\'s single answer.'),
            ('`(predict once)`', 'One decision.')],
     prediction=q('What does the program answer, and what is the hammer\'s score?',
                  {'A': 'hammer, with score 6: 3 features shared with the apple plus 3 with the pear',
                   'B': 'hammer, with score 2: it differs only in kind and place',
                   'C': 'a tie between the apple and the pear, which both score 10'},
                  'A', {'A': 'The score adds the features shared with each of the other two objects: 3 + 3 = 6.',
                        'B': 'The score counts shared features, not differences, and it adds both comparisons.',
                        'C': 'Apple and pear tie with each other at 10, but the rule picks the lowest score, 6.'}),
     why='''
1. Apple against pear: all 7 features match, so 7. Apple against hammer: living, powered, size match, so 3.
   The apple's score is 7 + 3 = **10**.
2. The pear's score is the same, **10**.
3. Hammer against apple: 3. Hammer against pear: 3. The hammer's score is **6**.
4. The lowest score is 6, so the rule answers **hammer**. The trace line `least: apple 10, pear 10, hammer 6` shows
   exactly these numbers.''',
     experiments=[('**Change a fact, not the rule.** Make the pear a tool kept in the garage. Now the apple is the one '
                   'that stands apart.',
                   APPLE.replace('(thing pear   (kind fruit) (living no) (natural yes) (edible yes) (powered no) (size small) (place kitchen))',
                                 '(thing pear   (kind tool)  (living no) (natural no)  (edible no)  (powered no) (size small) (place garage))'),
                   'changed', False)],
     after_experiments='The same rule now gives `least: apple 6, pear 10, hammer 10`: the answer moved because the facts moved.',
     diagnosis=q('Where is the definition of `least-shared-features` written?',
                 {'A': 'In the program', 'B': 'In the library everyday-v4, with a source', 'C': 'In the interpreter\'s Racket code'},
                 'B', {'A': 'The program only names the rule in `try`.',
                       'B': 'The library holds every rule; the program names one and supplies facts.',
                       'C': 'The interpreter has no rule in it. It evaluates what the library says.'}),
     transfer=q('Add a colour to each object: apple red, pear green, hammer grey. What does the program answer?',
                {'A': 'hammer, still with score 6', 'B': 'hammer, now with score 8', 'C': 'apple, because red stands out'},
                'A', {'A': 'All three colours differ, so the new feature adds nothing to any score: 10, 10, 6.',
                      'B': 'The hammer shares no colour with anyone, so its score does not rise.',
                      'C': 'Apple and pear differ in colour, but they still share 7 features; the apple scores 10.'}),
     edit='Make the hammer large: change its `(size small)` to `(size large)` and rerun the program cell. Predict the three '
          'scores first. (They become apple 9, pear 9, hammer 4: the hammer now shares only living and powered.)',
     explain_prompt='Explain why the program answered hammer, using the three scores and saying where the rule came from.',
     worked='''
**Prediction: A.** 3 + 3 = 6 for the hammer; 10 for each fruit.

**Diagnosis: B.** The rule lives in the library, with `(source "…")`; the program names it.

**Transfer: A.** A feature on which all three differ adds 0 to every score.

**One possible explanation:** The program gave three objects and seven facts about each. It named one library rule,
which counts the facts each object shares with the other two. The apple and the pear share 10 each, the hammer 6,
so the hammer is least like the others.''',
     boundary='The objects and features are authored for this lesson. They are not data.'),

dict(id='02', file='02_rules_and_policies', title='Several rules: the order of `try` is a claim',
     learn='Read each rule\'s answer separately, and see how the answer policy turns several answers into one.',
     question='Three rules give three different results. Which one becomes the program\'s answer?',
     situation='''
A real case from verification batch 02 (sample 01). A participant saw a **snowman**, an **ottoman** and a
**remote control**, and was asked which is least like the other two. Of the other 36 people shown these objects,
**34 picked the snowman**, 2 the remote control, and nobody the ottoman.

Three library rules look at this triplet differently:
- `odd-on-a-salient-feature`: the remote control is the only **powered** object;
- `least-shared-features`: the snowman and the remote control each share 7 features with the others, so it is a
  **tie**;
- `side-with-the-group`: most people picked the **snowman**.''',
     idea='''
A program may try several rules. Each gives its own answer. The **answer policy** in `answer-with` decides what the
program says:
- `first-rule-that-answers` takes the first single answer, in the order written in `try`. That order is a claim
  about which reasoning the person used first.
- `agreeing-rules` answers only if every rule that answers agrees; otherwise it reports a **conflict**.

A tie is not a single answer, so it does not count under either policy.''',
     library=['odd-on-a-salient-feature', 'salient-features', 'side-with-the-group'],
     program=SNOWMAN,
     forms=[('`(group NAME (picked OPTION COUNT) …)`', 'What other people chose. Shares are counts over the total.'),
            ('`(answer-with (first-rule-that-answers))`', 'The first single answer, in the order of `try`.'),
            ('`(answer-with (agreeing-rules))`', 'An answer only when all answering rules agree; otherwise a conflict.'),
            ('status `tie between …`', 'A rule that cannot separate two options.')],
     prediction=q('With `first-rule-that-answers`, what does the program answer?',
                  {'A': 'remote-control, because the first rule in `try` gives a single answer',
                   'B': 'snowman, because 34 of 36 people chose it',
                   'C': 'no answer, because the rules disagree'},
                  'A', {'A': 'The policy stops at the first single answer; the group rule is never consulted.',
                        'B': 'The group rule gives snowman, but it is listed third; the policy stops at the first.',
                        'C': 'Disagreement matters only under `agreeing-rules`.'}),
     why='''
1. `odd-on-a-salient-feature` checks edible, living, powered, in that order. Only the powered feature has exactly one
   object alone on it: the remote control. Answer: **remote-control** (`f = powered`).
2. The policy takes this answer at once. The other rules still run and are shown, but they do not decide.
3. The group rule's trace says `snowman 0.9`. That is 34 of 36 = 0.94: v0.4 prints shares to one decimal, a known
   display limit.
4. The participant in batch 02 picked the snowman. The order of `try` was fixed before the outcome, and it was wrong
   for this person.''',
     experiments=[('**Ask for agreement instead.** Same rules, `agreeing-rules`.',
                   SNOWMAN.replace('(answer-with (first-rule-that-answers))', '(answer-with (agreeing-rules))'), 'agreeing', False),
                  ('**Put the group first.** Same rules, a different order.',
                   SNOWMAN.replace('''(try odd-on-a-salient-feature
       least-shared-features
       side-with-the-group)''', '''(try side-with-the-group
       odd-on-a-salient-feature
       least-shared-features)'''), 'group_first', False)],
     after_experiments='Agreement gives a **conflict** between remote-control and snowman. Putting the group first gives '
                       '**snowman**. The facts did not change; only the stated order did.',
     diagnosis=q('Why does `least-shared-features` not count toward the conflict?',
                 {'A': 'A tie is not a single answer', 'B': 'It is listed second', 'C': 'It agrees with the group'},
                 'A', {'A': 'Its status is `tie between snowman and remote-control`; only single answers are compared.',
                       'B': 'Order does not matter to `agreeing-rules`.',
                       'C': 'It gives no single answer, so it agrees with nobody.'}),
     transfer=q('Delete the `group` clause and keep `agreeing-rules`. What is the answer?',
                {'A': 'remote-control', 'B': 'a conflict', 'C': 'no answer'},
                'A', {'A': 'Without a group, the group rule reports `unknown: needs a group`; the only single answer left is remote-control.',
                      'B': 'A conflict needs two different single answers; only one remains.',
                      'C': 'One rule still gives a single answer, and nothing disagrees with it.'}),
     edit='Swap the first two rules, so `least-shared-features` comes first, and keep `first-rule-that-answers`. The answer '
          'stays remote-control: the tie is skipped and the next rule answers.',
     explain_prompt='Explain how the same facts produced remote-control, a conflict, and snowman.',
     worked='''
**Prediction: A.** The first rule gives a single answer, and the policy stops there.

**Diagnosis: A.** A tie is not a single answer.

**Transfer: A.** The group rule cannot run without a group, and only remote-control remains.

**One possible explanation:** Each rule reached its own result: remote-control (the only powered object), a tie, and
snowman (34 of 36 people). The policy, not the facts, chose between them. First-rule-that-answers took
remote-control because it was listed first; agreement found two different answers and reported a conflict; listing
the group first gave snowman.''',
     boundary='Triplet and group counts: Psych-101 `hebart2023things`, batch-02 sample 01. Object features are authored.'),

dict(id='03', file='03_vague_words', title='A vague word gets its meaning from the library',
     learn='Select readings of a vague word by name, see each one tried in order, and see why a program may not write its own.',
     question='What does "cheap" mean when Maya says "I need a cheap car"?',
     situation=f'''
Maya: *"I need a cheap car to get to work. We have two kids."* Four cars:

| | price | seats | running cost |
|---|---|---|---|
| SUV | \\$38,000 | 7 | high |
| minivan | \\$12,000 | 7 | high |
| compact | \\$9,000 | 5 | low |
| sedan | \\$15,000 | 5 | medium |

"Cheap" can be read against three levels of information:
- **her own budget**, which she did not state;
- **her group**: households earning \\$50–60k paid \\$14,000 typically;
- **the population**: \\$20,000 typically.

The rule `meet-the-needs-then-lowest-running-cost` keeps the cheap cars that seat her household of four, then
picks the lowest running cost.''',
     idea='''
The library defines the word `cheap` with three **named readings**, each with a source. The program **selects** them by
name, most specific first:

```racket
(reads cheap as own-budget group-typical-price population-typical-price)
```

Each selection is a separate **candidate**, and `first-candidate-that-answers` takes the first that gives a single
answer. A program may not write a reading: if it could, it could make "cheap" mean whatever reaches the choice.
Codex's review showed exactly that: `(is o suv)` made the SUV "cheap".''',
     library=['cheap', 'meet-the-needs-then-lowest-running-cost'],
     program=CAR,
     forms=[('`(reads WORD as READING …)`', 'Selects library readings of WORD, by name, most specific first.'),
            ('`(group NAME (by FIELD) (FIELD VALUE) …)`', 'A group and facts about it, such as `typical-price`.'),
            ('`(population (FIELD VALUE) …)`', 'Facts about everyone.'),
            ('`(answer-with (first-candidate-that-answers))`', 'The first candidate, in search order, with a single answer.')],
     prediction=q('Which candidate gives the program\'s answer?',
                  {'A': 'the own-budget reading, because it is the most specific',
                   'B': 'the group reading (\\$14,000), because the own-budget reading lacks a budget',
                   'C': 'the population reading (\\$20,000), because it covers most cars'},
                  'B', {'A': 'It is tried first, but Maya stated no budget: its status is unknown, not an answer.',
                        'B': 'The first candidate cannot be evaluated; the second answers compact.',
                        'C': 'It also answers compact, but it comes third in the search order.'}),
     why='''
1. **Own budget:** the rule needs `the budget of person`; there is none. Status: `unknown: needs the budget of person`.
2. **Group, \\$14,000:** cheap cars are the minivan (\\$12,000) and the compact (\\$9,000). Both seat 4 or more. Running
   costs: minivan high (2), compact low (0). Answer: **compact**. This is the program's answer.
3. **Population, \\$20,000:** minivan, compact and sedan are cheap and seat four; the compact still runs cheapest.
   It also answers **compact**, but it comes later in the order.''',
     experiments=[('**Try to write a reading.** A program that defines "cheap" as under \\$40,000 is rejected.',
                   CAR.replace('(reads cheap as own-budget group-typical-price population-typical-price)',
                               '(reads (cheap o) as (at-most (the price of o) 40000))'), 'written', False),
                  ('**Name a reading the library does not have.** Also rejected.',
                   CAR.replace('(reads cheap as own-budget group-typical-price population-typical-price)',
                               '(reads cheap as cheapest-in-town)'), 'unknown_reading', False)],
     after_experiments='Both are rejected before anything runs. To use a new meaning of "cheap", it has to be added to the '
                       'library with a source, where it can be reviewed.',
     diagnosis=q('Why may a program not write `(at-most (the price of o) 40000)`?',
                 {'A': '\\$40,000 is too high to be cheap',
                  'B': 'A program that writes its own meanings can make any choice look explained',
                  'C': 'Racket cannot read the expression'},
                 'B', {'A': 'The number is not the problem; any written expression is rejected.',
                       'B': 'Meanings must come from the library, with a source, so they are chosen before the outcome.',
                       'C': 'It is valid syntax; the grammar forbids it on purpose.'}),
     transfer=q('A library reading declares values the program supplies. Which selection is accepted?',
                {'A': '`(reads most-people-like-me as (at-least-n-people-and-a-majority 30 0.5))`',
                 'B': '`(reads most-people-like-me as (at-least-n-people-and-a-majority (the people of person) 0.5))`',
                 'C': 'both'},
                'A', {'A': 'Only literal numbers or names may be supplied.',
                      'B': 'Rejected: "given literal values only, not (the people of person)".',
                      'C': 'The second passes an expression, which is rejected.'}),
     edit='Change the group\'s `(typical-price 14000)` to `(typical-price 8000)` and rerun. No car costs \\$8,000 or less, so '
          'the group reading gives no answer, and the population reading answers compact.',
     explain_prompt='Explain what "cheap" meant in the program\'s answer, which facts made it so, and why the first reading did not answer.',
     worked='''
**Prediction: B.** Own budget: unknown. Group: compact.

**Diagnosis: B.** A program that writes its meanings can fit any outcome.

**Transfer: A.** Values are literals; expressions are rejected.

**One possible explanation:** "Cheap" had three readings in the library. Maya named no budget, so the first could not
be evaluated. Against her group's typical \\$14,000, the cheap cars were the minivan and the compact; both seat four,
and the compact costs least to run.''',
     boundary='Figures are illustrative (the Foundation v2.4 cheap-car example).'),

dict(id='04', file='04_missing_evidence', title='Missing evidence is not a "no"',
     learn='Tell apart "unknown: needs X", "no answer" and "not applicable", and see how a policy reports what it skipped.',
     question='If Maya never stated a budget, is a car "cheap" by her own budget?',
     situation='''
Take the cheap-car program with only one reading, `own-budget`. Three versions of Maya:

| Maya's budget | cars that seat 4 and cost that much or less | what the program should say |
|---|---|---|
| not stated | cannot be known | unknown: needs her budget |
| \\$8,000 | none (the cheapest, the compact, is \\$9,000) | no answer: nothing qualifies |
| \\$10,000 | the compact | compact |

In the first row the answer is not "no car is cheap". It is "I don't know".''',
     idea='''
v0.4 has a value for missing evidence, **unknown**, which carries the list of what is missing. It passes through every
calculation: a comparison with an unknown is unknown, and an `if` or `cond` with an unknown condition takes no
branch. So a rule never quietly falls through to an `otherwise` because a fact is missing.

Statuses a rule can report: `answers` · `tie between …` · `no answer` (the rule ran and decided nothing) ·
`not applicable` (a `needs` condition is false, e.g. no earlier trial) · `unknown: needs …` · `invalid: … is not an
option`.''',
     library=['cheap', 'compare-income-with-the-middle'],
     program=OWN_ONLY,
     forms=[('status `unknown: needs X`', 'X was needed and not given.'),
            ('status `no answer`', 'Everything needed was given; the rule decided nothing.'),
            ('`(needs …)` in a library rule', 'What the rule requires; missing items make the rule unknown.')],
     prediction=q('With no budget stated, what is the rule\'s status?',
                  {'A': 'no answer: no car is cheap', 'B': 'unknown: needs the budget of person', 'C': 'compact, the cheapest car'},
                  'B', {'A': '"No car is cheap" would be a claim; without a budget it cannot be made.',
                        'B': 'The comparison `price at most budget` is unknown for every car, so the rule is unknown.',
                        'C': 'Nothing in the rule says to fall back to the cheapest car.'}),
     why='''
1. For each car, `(at-most (the price of o) (the budget of person))` needs the budget. It is missing, so every
   comparison is **unknown**.
2. `those o in (options) where …` cannot tell which cars qualify, so the list is unknown, and so is the choice.
3. The rule's status is `unknown: needs the budget of person`, and the program has no answer.''',
     experiments=[('**Budget \\$8,000.** Every comparison can be made, and no car qualifies.',
                   OWN_ONLY.replace('(person (household-size 4)', '(person (budget 8000) (household-size 4)'), 'b8000', False),
                  ('**Budget \\$10,000.** The compact qualifies.',
                   OWN_ONLY.replace('(person (household-size 4)', '(person (budget 10000) (household-size 4)'), 'b10000', False),
                  ('**A policy that skips a rule says so.** A satisfaction question with three rules. The person\'s answer '
                   'about their finances lately is missing, so the first rule is unknown.', SATISFACTION, 'satisfaction', False),
                  ('**Remove the median income too.** Now the second rule is also unknown. In v0.2 it answered the middle '
                   'option through its `otherwise` branch.',
                   SATISFACTION.replace('(population (median-income "$60,000 to $74,999")\n              ', '(population '), 'no_median', False)],
     after_experiments='''
- \\$8,000: `no answer` (`among: none`). \\$10,000: **compact**.
- Satisfaction: `compare-with-own-past` is `unknown: needs the financial-situation-lately of person`. The next rule
  compares income: two brackets below the middle (`d = -2`) gives **not-satisfied-at-all**. The note names the
  skipped rule and why.
- Without the median, `compare-income-with-the-middle` is unknown too, and the group rule answers
  **more-or-less-satisfied**. Both skipped rules are named.''',
     diagnosis=q('Without the median income, which rule answers the satisfaction question?',
                 {'A': 'compare-income-with-the-middle, with the middle option', 'B': 'side-with-the-group', 'C': 'none'},
                 'B', {'A': 'That was v0.2\'s error: the missing difference fell through to `otherwise`.',
                       'B': 'Both earlier rules are unknown and are skipped, with the reason named in the note.',
                       'C': 'The group rule has everything it needs.'}),
     transfer=q('Budget \\$12,000, own-budget reading only. What is the answer?',
                {'A': 'minivan', 'B': 'compact', 'C': 'no answer'},
                'B', {'A': 'The minivan (\\$12,000) qualifies, but its running cost is high; the compact\'s is low.',
                      'B': 'Minivan and compact qualify; the compact runs cheapest.',
                      'C': 'Two cars qualify.'}),
     edit='In the satisfaction program, add `(financial-situation-lately better)` to `person`. The first rule now answers '
          'one step above the group\'s usual answer (more-or-less), which is pretty-well-satisfied.',
     explain_prompt='Explain the difference between "unknown" and "no answer", using the \\$8,000 budget and the missing budget.',
     worked='''
**Prediction: B.** Without a budget, no comparison can be made.

**Diagnosis: B.** Both earlier rules lack a fact; the group rule answers; the note names both.

**Transfer: B.** Two cars qualify; the compact costs less to run.

**One possible explanation:** With a budget of \\$8,000 the program checked every car and found none cheap enough that
seats four: that is a result, "no answer". With no budget it could check nothing: that is "unknown", and it names the
missing budget, so a later fact can resolve it.''',
     boundary='Figures are illustrative.'),

dict(id='05', file='05_search', title='Search: which combinations reach what she chose?',
     learn='Run `explain` after the outcome, read each candidate\'s role, and tell "explained", "unresolved" and "no path" apart.',
     question='Maya bought the compact. Which combinations of rule and reading reach that?',
     situation='''
The cheap-car program has 3 candidates: one rule with three readings of "cheap". Before the outcome, it predicted the
**compact**, by the group reading.

Maya bought the compact. Now ask the other way: which candidates reach what she did? And what if she had bought the
SUV?''',
     idea='''
`(explain NAME (observed CHOICE))` runs every candidate of the program and compares each with the observed choice. It
never feeds the choice into a candidate.

- **explained**: at least one candidate reaches the choice;
- **unresolved**: none of the evaluated candidates reaches it, and some could not be evaluated (missing evidence);
- **no path**: every candidate was evaluated, and none reaches it.

Each candidate is labelled **the prediction's rule** (the one the prediction used) or **alternative hypothesis**. A
path found only by an alternative shows the library and facts *can* produce the choice, not that the program predicted
it.''',
     library=[],
     program=CAR,
     explain='(explain cheap-car (observed compact))',
     forms=[('`(explain NAME (observed CHOICE …))`', 'Search the program NAME for candidates reaching the observed choices.'),
            ('role', '"the prediction\'s rule" or "alternative hypothesis".'),
            ('outcome', 'explained · unresolved · no path.')],
     prediction=q('How many of the 3 candidates reach the compact?',
                  {'A': '3', 'B': '2', 'C': '1'},
                  'B', {'A': 'The own-budget candidate cannot be evaluated: no budget.',
                        'B': 'Group and population readings both give compact; own-budget is unknown.',
                        'C': 'The population reading also reaches compact.'}),
     why='''
1. Own-budget: `unknown: needs the budget of person`.
2. Group reading: compact. It is the candidate the prediction used: **the prediction's rule**.
3. Population reading: compact. An **alternative hypothesis** that reaches the same choice.
4. Outcome: **explained**, 2 of 3 candidates.''',
     experiments=[('**If she had bought the SUV.**', '(explain cheap-car (observed suv))', 'suv', True),
                  ('**Add a budget of \\$10,000 and ask about the SUV again.**',
                   CAR.replace('(person (household-size 4)', '(person (budget 10000) (household-size 4)')
                   + '\n\n(explain cheap-car (observed suv))', 'suv_with_budget', True)],
     after_experiments='''
- SUV, no budget: **unresolved**. The two evaluated candidates give compact; the third could not be evaluated.
- SUV, budget \\$10,000: **no path**. All 3 candidates were evaluated and all give compact.

Note what "unresolved" does not claim: no budget would in fact make the SUV the answer here (the compact always runs
cheapest), but the search does not reason about budgets that were never given. It reports only that it could not
evaluate one candidate.''',
     diagnosis=q('Why is the SUV "unresolved" rather than "no path" without a budget?',
                 {'A': 'One candidate lacked evidence, so the search cannot say that none reaches the SUV',
                  'B': 'The SUV was the prediction', 'C': 'The SUV is too expensive for every reading'},
                 'A', {'A': '"No path" requires every candidate to be evaluated.',
                       'B': 'The prediction was the compact.',
                       'C': 'That is true for the two evaluated readings, but the third was not evaluated.'}),
     transfer=q('With the \\$10,000 budget, how many candidates reach the compact?',
                {'A': '3', 'B': '2', 'C': '1'},
                'A', {'A': 'All three readings are now evaluated and all give compact; own-budget becomes the prediction\'s rule.',
                      'B': 'The own-budget reading now has its budget.',
                      'C': 'Every reading gives compact.'}),
     edit='Change the compact\'s `(seats 5)` to `(seats 3)`, rerun the program and search for `sedan`. The group reading now '
          'gives the minivan and the population reading the sedan: 1 of 3 candidates reaches the sedan, an alternative '
          'hypothesis.',
     explain_prompt='Explain why the compact is "explained" but the SUV is "unresolved", and what changes with a budget.',
     worked='''
**Prediction: B.** Two readings reach compact; one is unknown.

**Diagnosis: A.** "No path" needs every candidate evaluated.

**Transfer: A.** With a budget, all three answer compact.

**One possible explanation:** The search tried "cheap" at three levels. Two of them made the compact the choice, so
the compact is explained. None of the evaluated ones gave the SUV; one could not be tried for lack of a budget, so
the SUV stays unresolved until that fact is known. With the budget, all three give compact and the SUV has no path.''',
     boundary='Figures are illustrative.'),

dict(id='06', file='06_events_and_replay', title='Events: a rule sees only the past',
     learn='Feed a program a sequence of choices, see each prediction use only earlier ones, and pick a rule by replaying earlier trials.',
     question='Which deck will this player draw next, and which rule should decide?',
     situation='''
A player draws cards from four decks, A–D, 14 times (`data/cards.json`, shown below). Two big losses: deck A cost
250 at trial 3; deck C cost 1,250 at trial 8. After that the player moved to deck D.

The program predicts trials 11–14. To choose a rule, it replays trials 5–10: for each earlier trial, would the rule
have predicted what the player drew, using only the draws before it?''',
     idea='''
`(events from FILE … ordered-by trial choice-in deck)` gives the program the draws, **sorted by trial**. When a rule
predicts trial *t*, it sees only the draws before *t*. `(the-rule-that-best-replays trials 5 to 10)` picks the rule
with the most correct replays; a tie goes to the rule listed first in `try`, and the note says so. The replay range
must end before the first predicted trial.''',
     library=['avoid-decks-with-a-big-loss', 'big-loss', 'stay-after-a-gain-switch-after-a-loss'],
     show_data='show_events("data/cards.json")',
     program=CARDS,
     forms=[('`(events from FILE under KEY ordered-by FIELD choice-in FIELD)`', 'A sequence of earlier choices, sorted by FIELD.'),
            ('`(the-rule-that-best-replays trials A to B)`', 'Choose the rule that best reproduces trials A–B.'),
            ('`(predict (each trial from A to B))`', 'One decision per trial.'),
            ('`(reads big-loss as (more-than-k-times-the-usual-win 2))`', 'A big loss is more than twice the deck\'s usual win.')],
     prediction=q('At trial 11, what does `avoid-decks-with-a-big-loss` choose?',
                  {'A': 'C: its average win so far is the highest',
                   'B': 'B: A and C have had big losses; B and D both average 50, and B is listed first',
                   'C': 'D: it is the deck drawn last'},
                  'B', {'A': 'C lost 1,250, more than twice its usual win of 100, so it is excluded.',
                        'B': 'Trace: `among: B, D`, `most: B 50, D 50`; the tie is broken by listed order.',
                        'C': 'That is `keep-to-the-same-deck`.'}),
     why='''
1. Replay of trials 5–10: `stay-after-a-gain-switch-after-a-loss` 5 of 6, `avoid-decks-with-a-big-loss` 4 of 6,
   `keep-to-the-same-deck` 5 of 6. `stay-after…` and `keep-to-the-same-deck` tie at 5; `stay-after…` is listed
   first, so it decides.
2. Trial 11: the last draw (trial 10) was D with a gain, so `stay-after…` predicts **D**.
3. Trials 12–13: **D** again. Trial 14: the last draw (trial 13) was B with a gain: **B**.
4. The file holds the actual draws too: 11 D, 12 D, 13 B, 14 D. Two of four match.''',
     experiments=[('**A replay that reaches a predicted trial is rejected.**',
                   CARDS.replace('trials 5 to 10', 'trials 5 to 12'), 'overlap', False),
                  ('**Trial 1 has no past.** With `first-rule-that-answers`, predict trials 1 and 2.',
                   CARDS.replace('(answer-with (the-rule-that-best-replays trials 5 to 10))', '(answer-with (first-rule-that-answers))')
                   .replace('from 11 to 14', 'from 1 to 2'), 'first_trials', False)],
     after_experiments='''
- Replaying 5–12 is rejected: it would choose the rule on trials 11 and 12, which the program predicts.
- At trial 1 every rule is `not applicable`: they need an earlier draw, and there is none. At trial 2 they answer A.''',
     diagnosis=q('If the same draws were stored in the file in reverse order, would the predictions change?',
                 {'A': 'No: events are sorted by trial before any rule sees them', 'B': 'Yes: "latest" would be trial 1', 'C': 'The program is rejected'},
                 'A', {'A': 'v0.4 sorts by the `ordered-by` field; v0.2 used file order, and its predictions changed.',
                       'B': 'That was v0.2\'s behaviour, which the review caught.',
                       'C': 'Order in the file is fine; only missing or duplicate trial numbers are rejected.'}),
     transfer=q('Suppose trial 10 had been D with a net loss. What would `stay-after-a-gain-switch-after-a-loss` predict for trial 11?',
                {'A': 'D', 'B': 'the other deck with the best average so far', 'C': 'A, the first deck listed'},
                'B', {'A': 'After a loss the rule switches.',
                      'B': 'After a net loss it moves to the other deck with the best average so far.',
                      'C': 'Listed order only breaks ties.'}),
     edit='Change the replay range to `trials 7 to 10` and rerun. The replay scores become 3, 2 and 3 of 4; the tie again '
          'goes to `stay-after…`. Then move `keep-to-the-same-deck` to the top of `try`: the same predictions, now by that rule.',
     explain_prompt='Explain how the program chose its rule, and why its prediction for trial 11 used only trials 1–10.',
     worked='''
**Prediction: B.** A and C had big losses; B and D average 50; B is listed first.

**Diagnosis: A.** Sorting by trial makes file order irrelevant.

**Transfer: B.** A loss makes the rule switch to the best-average other deck.

**One possible explanation:** The program tested each rule on trials 5–10, each time using only earlier draws. Two
rules tied at 5 of 6; the one listed first was used. At trial 11 the last draw was a gain on D, so the rule stayed
with D.''',
     boundary='The draws are authored for this lesson. The rules were written for Psych-101 card-deck data (batches 01–02).'),

dict(id='07', file='07_scales_and_relations', title='Scales and relations: mirror by position',
     learn='Mirror a rating on an ordered scale, declare how two statements relate, and let checks decide which rule to trust.',
     question='Someone agrees strongly with "I seldom feel blue". How would they rate "I often feel blue"?',
     situation='''
A questionnaire on a 1–5 scale (1 disagree, 3 neutral, 5 agree). The person rated "I seldom feel blue" **5**. The
statement "I often feel blue" is hidden. The IPIP scoring keys treat the two as opposites; that is a **hypothesis**
about how this person reads them.

Four pairs of opposite statements they did rate act as a check:

| statement | rating | its opposite | rating | mirror of the second | within one step? |
|---|---|---|---|---|---|
| life of the party | 4 | keep in the background | 2 | 4 | yes (0) |
| stressed out easily | 2 | relaxed most of the time | 5 | 1 | yes (1) |
| sympathize with others | 5 | little concern for others | 1 | 5 | yes (0) |
| quick to understand | 4 | difficulty with abstract ideas | 4 | 2 | no (2) |

3 of 4 pass. The library's `answers-follow-meanings` requires at least 3.''',
     idea='''
- `(options on-scale (1 disagree) …)` declares an ordered scale. `(mirror X on the-scale)` returns the option at the
  mirrored **position**: on 1–5, 5 ↔ 1, 4 ↔ 2.
- A relation between statements (`opposite-of`, `same-meaning-as`) must be **declared in the library**, with a
  source. An undeclared relation is rejected.
- A check counts only if it is declared `opposite-of`.
- `(answer-with (if CONDITION RULE RULE))` uses the first rule when the condition holds, else the second.''',
     library=['opposite-of', 'answered-as-opposites', 'answers-follow-meanings', 'use-the-related-statement'],
     program=SELF,
     forms=[('`(options on-scale (VALUE LABEL) …)`', 'An ordered scale.'),
            ('`(thing S (relation R) (partner P))`', 'S relates to P by R, a relation declared in the library.'),
            ('`(check A opposite-of B)`', 'A pair used to test whether answers follow the stated relations.'),
            ('`(answer-with (if C R1 R2))`', 'R1 if C holds, else R2.')],
     prediction=q('What does the program answer for "I often feel blue"?',
                  {'A': '1: the mirror of 5', 'B': '2: the most common answer in the group', 'C': '5: the same as the partner'},
                  'A', {'A': '3 of 4 checks pass, so the related statement is used, and 5 mirrors to 1.',
                        'B': 'That is the group rule, used only if the checks fail.',
                        'C': 'The relation is opposite, not same-meaning.'}),
     why='''
1. Checks: 3 of 4 answered as opposites (table above), so `answers-follow-meanings` holds.
2. The policy uses `use-the-related-statement`. The relation is `opposite-of`; the partner's rating is 5; position 5
   of 5 mirrors to position 1: **1**.
3. The group rule would say **2** (30% of 800 respondents). It is shown but not used.''',
     experiments=[('**Fail a check.** "I keep in the background" rated 4 instead of 2: now only 2 of 4 pass.',
                   SELF.replace('(thing "I keep in the background." (rating 2))', '(thing "I keep in the background." (rating 4))'), 'fails', False),
                  ('**An uneven scale.** Codes 0, 1, 3, 7. The partner is rated 1, the second position.', UNEVEN, 'uneven', False),
                  ('**An undeclared relation.** Rejected before anything runs.',
                   UNEVEN.replace('(relation opposite-of)', '(relation contrary-to)'), 'undeclared', False)],
     after_experiments='''
- 2 of 4 checks: the condition fails, and the group rule answers **2**.
- Uneven scale: position 2 of 4 mirrors to position 3, code **3**. Arithmetic (0 + 7 − 1 = 6) would give a code that
  is not on the scale; v0.2 did that.
- `contrary-to` is rejected: not declared in the library.''',
     diagnosis=q('On a scale 10 / 20 / 40, what is the mirror of 20?',
                 {'A': '30', 'B': '20', 'C': 'rejected'},
                 'B', {'A': '10 + 40 − 20 is arithmetic on codes; 30 is not an option.',
                       'B': '20 is the middle position, which mirrors to itself.',
                       'C': 'Mirroring any option on the scale is allowed.'}),
     transfer=q('If "difficulty with abstract ideas" were rated 2 instead of 4, what would the program answer?',
                {'A': '1, with 4 of 4 checks passing', 'B': '2, with the group', 'C': 'no answer'},
                'A', {'A': 'Mirror of 2 is 4, matching "quick to understand" 4; all checks pass; the related statement still gives 1.',
                      'B': 'More checks pass, not fewer.',
                      'C': 'The related statement answers.'}),
     edit='Declare the four checks `same-meaning-as` instead of `opposite-of`. No check counts any more (a check must be a '
          'declared opposite), so the program sides with the group: 2.',
     explain_prompt='Explain how the checks decided which rule to use, and how 5 became 1.',
     worked='''
**Prediction: A.** Checks pass; the mirror of 5 is 1.

**Diagnosis: B.** Mirroring is by position; 20 is the middle.

**Transfer: A.** All four checks pass; the answer is unchanged.

**One possible explanation:** The person answered three of four opposite pairs as opposites, so the program trusted
the opposite relation. They fully agreed with "I seldom feel blue", so it predicted full disagreement with "I often
feel blue".''',
     boundary='Statements from the IPIP-50; ratings and group shares are authored for this lesson.'),

dict(id='08', file='08_groups_and_conflicts', title='Groups: the most detailed first, and conflicts reported',
     learn='Let the most detailed groups answer first, see a conflict reported instead of hidden, and read "people like me" as a stated threshold.',
     question='Two equally detailed groups of "people like me" voted differently. What should the program say?',
     situation='''
A voter in the South, income \\$50–60k, Protestant. How did people like them vote in 2020?

| group | defined by | people | Biden | Trump |
|---|---|---|---|---|
| same region and income | 2 fields | 67 | 54% | 43% |
| same region and religion | 2 fields | 485 | 44% | 54% |
| same region | 1 field | 806 | 53% | 44% |

The two most detailed groups disagree. (Modelled on batch-01 sample 07, where the voter reported Trump.)''',
     idea='''
- `(reads most-people-like-me as (at-least-n-people-and-a-majority 30 0.5))`: a group counts only with at least 30
  people and one answer above half.
- `(most-detailed-group-first reporting conflicts)`: groups defined by the most fields answer first. If they
  disagree, the answer is a **conflict**, naming who says what, not whichever group was listed first.''',
     library=['most-people-like-me', 'side-with-the-group'],
     program=VOTE,
     forms=[('`(group NAME (by FIELD …) (people N) (share OPTION S) …)`', 'A group, what defines it, its size and its shares.'),
            ('`(answer-with (most-detailed-group-first reporting conflicts))`', 'Most detailed groups first; disagreement is reported.')],
     prediction=q('What does the program answer?',
                  {'A': 'biden, the first group listed', 'B': 'trump, the largest two-field group', 'C': 'a conflict'},
                  'C', {'A': 'Listing order does not decide between equally detailed groups.',
                        'B': 'Size is not a tiebreaker; both groups pass the 30-person threshold.',
                        'C': 'Both two-field groups count and they disagree: biden versus trump.'}),
     why='''
1. Two-field groups: region and income (67 people, 54% Biden) and region and religion (485 people, 54% Trump). Both
   have at least 30 people and a majority, so both count.
2. They disagree, so the answer is a **conflict**: "same region and income says biden; same region and religion says
   trump".
3. The one-field group (53% Biden) is never reached.''',
     experiments=[('**Search the conflict for what the voter did.** The voter reported Trump.',
                   '(explain presidential-vote (observed trump))', 'search', True),
                  ('**A small group does not count.** Region and income with 25 people instead of 67.',
                   VOTE.replace('(people 67)', '(people 25)'), 'small', False)],
     after_experiments='''
- Search: 1 of 3 candidates reaches Trump, the region-and-religion group. It is an alternative hypothesis: the
  prediction was a conflict, so no rule made it.
- With 25 people, region and income is below 30 and gives no answer. Region and religion alone answers **trump**.''',
     diagnosis=q('Why is "same region" (53% Biden) not used?',
                 {'A': 'It is less detailed, and the two-field groups answered', 'B': 'It has too few people', 'C': 'It disagrees with the others'},
                 'A', {'A': 'Less detailed groups are reached only when no more detailed group answers.',
                       'B': 'It has 806.', 'C': 'It agrees with one of them.'}),
     transfer=q('Change the religion group to 48% Biden and 50% Trump. What is the answer?',
                {'A': 'biden', 'B': 'a conflict', 'C': 'trump'},
                'A', {'A': '50% is not more than half, so that group does not count; region and income answers biden alone.',
                      'B': 'A conflict needs two counting groups.',
                      'C': 'Trump at exactly 50% is not a majority under this reading.'}),
     edit='Raise the threshold: `(at-least-n-people-and-a-majority 500 0.5)`. Neither two-field group has 500 people, so '
          'the one-field group answers: biden.',
     explain_prompt='Explain why the program reported a conflict, and what one extra fact could settle it.',
     worked='''
**Prediction: C.** Two counting groups at the same level disagree.

**Diagnosis: A.** Detail comes first; the region group is a fallback.

**Transfer: A.** 50% is not a majority, so only the income group counts.

**One possible explanation:** People like this voter by income leaned Biden; by religion, Trump. Both groups were
large enough and equally specific, so the program said it could not choose. A fact about which description fits the
voter better, such as a stated reason, would settle it.''',
     boundary='Shares modelled on GSS batch-01 sample 07; figures rounded.'),
]


# ---------------------------------------------------------------- build

SETUP = '''
from pathlib import Path
import sys
HERE = next(p for p in (Path.cwd(), *Path.cwd().parents, Path.cwd() / 'learning/notebooks/decision-dsl/search-v0.4')
            if (p / 'tutorial.py').is_file())
sys.path.insert(0, str(HERE))
from tutorial import *
start('{id}')
'''

HOW = '''
## Run the example

Select **SolveIt (GPT-5.6)** and run each cell with **Shift+Enter**, starting with the setup cell. A cell that starts
with `%%dsl NAME` holds only DSL: it runs in Racket (grammar v0.4) and keeps the result as `NAME`. The next cell,
`show(NAME)`, is Python that displays it. `%%check_understanding` checks your answers offline.
'''


def questions_md(label, key, qq):
    return (f'**{label}: {qq["text"]}**\n\n' + '\n'.join(f'- **{k}.** {v}' for k, v in qq['options'].items()))


def build(L):
    cells = []
    md = lambda t: cells.append(nbf.v4.new_markdown_cell(t.strip()))
    code = lambda t: cells.append(nbf.v4.new_code_cell(t.strip()))
    md(f'# {L["id"]} · {L["title"]}\n\n**search-v0.4 tutorial · Foundation v2.4 · 2026-09-27**\n\n'
       f'**What you will learn:** {L["learn"]}\n\n**{L["question"]}**')
    md('## The situation\n' + L['situation'])
    md('## The idea\n' + L['idea'])
    if L['library']:
        md('**The library entries this lesson uses** (`everyday-v4`). Programs name them; only the library defines them.'
           '\n\n```racket\n' + '\n\n'.join(library_text(n) for n in L['library']) + '\n```')
    md(HOW)
    code(SETUP.format(id=L['id']))
    if L.get('show_data'):
        md('**The data the program reads:**')
        code(L['show_data'])
    md('## Predict before running\n\n' + questions_md('Prediction', 'prediction', L['prediction'])
       + '\n\nReplace `?` with **A**, **B** or **C**, then run the cell.')
    code('%%check_understanding\nprediction = ?')
    md('## The program\n\nRead it top to bottom, then run it.\n\n| Form | Meaning here |\n|---|---|\n'
       + '\n'.join(f'| {a} | {b} |' for a, b in L['forms']))
    code('%%dsl result\n' + L['program'])
    code('show(result)')
    if L.get('explain'):
        md('**Now the search**, after the outcome: Maya bought the compact.')
        code('%%dsl search\n' + L['explain'])
        code('show(search)')
    md('## Why that result follows\n' + L['why'])
    md('## Experiments\n\nEach cell below is a complete DSL cell. Run it and compare with the result above.')
    for text, program, name, is_search in L['experiments']:
        md(text)
        code(f'%%dsl {name}\n{program}')
        code(f'show({name})')
    md('**What changed:**\n' + L['after_experiments'])
    md('## Check the idea, then transfer it\n\n' + questions_md('Diagnosis', 'diagnosis', L['diagnosis']) + '\n\n'
       + questions_md('Transfer', 'transfer', L['transfer']))
    code('%%check_understanding\ndiagnosis = ?\ntransfer = ?')
    md('## Edit the DSL yourself\n\n' + L['edit'] + '\n\nChange one thing at a time, rerun the program cell and its `show` '
       'cell, and compare.')
    md('## Explain it without the code\n\n' + L['explain_prompt'] + ' Use the actual facts and numbers, not only the names of forms.')
    md('**My explanation:**\n\n_Write here._')
    md('## Worked answers\n' + L['worked'])
    md(f'*{L["boundary"]}*')
    nb = nbf.v4.new_notebook()
    nb['cells'] = cells
    nb['metadata'] = {'kernelspec': {'display_name': 'SolveIt (GPT-5.6)', 'language': 'python', 'name': 'solveit'},
                      'language_info': {'name': 'python'}}
    nbf.write(nb, HERE / f'{L["file"]}.ipynb')
    return L['file']


if __name__ == '__main__':
    questions = {L['id']: {k: {'answer': L[k]['answer'], 'feedback': L[k]['feedback']} for k in ('prediction', 'diagnosis', 'transfer')}
                 for L in LESSONS}
    (HERE / 'questions.json').write_text(json.dumps(questions, indent=1) + '\n')
    for L in LESSONS:
        print('wrote', build(L) + '.ipynb')
