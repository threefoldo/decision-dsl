"""Build the three Foundation v2.4 teaching notebooks in this folder (SolveIt Python kernel).

DSL programs sit alone in `%%dsl NAME` cells and run in Racket (run-search.rkt). Every other code cell is
Python (search_view.py) that shows the result. Run from this folder:
    python make_notebooks.py
    jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=solveit 0*.ipynb
"""
from pathlib import Path

import nbformat as nbf

OUT = Path(__file__).resolve().parent

SETUP = '''
from pathlib import Path
import sys
HERE = next(p for p in (Path.cwd(), *Path.cwd().parents, Path.cwd() / 'learning/notebooks/decision-dsl/search-v2.4')
            if (p / 'run-search.rkt').is_file())
sys.path.insert(0, str(HERE))
from search_view import *
print('Ready: %%dsl cells run in Racket (run-search.rkt); other cells are Python (search_view.py).')
'''

HOWTO = '''
## How to use this notebook

Select the **SolveIt (GPT-5.6)** kernel and Restart & Run All.

- **DSL cells** start with `%%dsl NAME` and contain only the DSL program. The cell runs in Racket, and the search
  result is stored in the Python variable `NAME`. Edit the program and rerun the cells below it.
- **Python cells** only display that result: tables, pictures and quality scores.

The notation and its reference engine (`search-sketch.rkt`) sketch what Foundation v2.4 asks for. They are not
DSL v0.2, which cannot search (§7). The rules come from `library-everyday-v0.dsl`, an illustrative library. All
figures are illustrative, not data. Empty `%prompt` cells make no model call.
'''

LEGEND = '''
**Reading the pictures.**
- **Search picture:** one row per attempt, in the order it ran. The colored blocks show where each vague word was
  read: dark blue for this person, light blue for the group, grey for the population.
- **Problem-space picture:** facts, statements, meanings and rules in the path have blue borders. Arrows show which
  fact fed which meaning or rule, and a dashed arrow marks the fact that places the person in the group. The chosen
  option is filled blue when the path reaches it. Removed options are orange, labeled with what removed them.
- **Step grid:** one row per option and one column per meaning or rule, applied left to right. Green passes, orange
  is removed, yellow is kept by a weighing rule, dark blue is best so far, light blue is lower.
'''


def notebook(file, title, intro, program, predict, readout, whatifs, lesson):
    cells = []
    md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))
    code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))
    md(f'# {title}\n\n**Foundation v2.4 illustration · 2026-09-25 · proposed notation, reference engine, '
       f'illustrative figures**\n\n{intro}')
    md(HOWTO)
    code(SETUP)
    md('## The problem, in the DSL\n\nEverything the search may use is in this program: this person\'s facts, the '
       'group and population facts, the options, what the person said, and the choice. Meanings and rules come from '
       'the library it names.')
    code('%%dsl result\n' + program.strip())
    md('## Predict\n\n' + predict)
    code('%prompt')
    md('## 1. Which rules does the search find?\n\nThe program names no rules. The search checks every library '
       'rule\'s condition against the problem and keeps those that apply.')
    code('show_found_rules(result)')
    md('## 2. The search, in order\n\nEach attempt fixes one reading of every vague word, plus a weighing rule where a '
       'soft limit meets a stated reason. Attempts run from the most specific reading to the most general.\n\n' + LEGEND)
    code('show_trace(result)')
    code('draw_search(result)')
    md('## 3. The path it found')
    code('draw_space(result, best(result))')
    code('draw_steps(result, best(result))')
    md(readout)
    md('## 4. How good is each path?\n\nFoundation v2.4 §6 ranks the paths that pass the gate by specificity (person '
       'before group before population), coverage of what was said, and economy (fewer facts and rules).')
    code('show_quality(result)')
    for i, (head, text, dsl_cell, py_cells, after) in enumerate(whatifs, 5):
        md(f'## {i}. {head}\n\n{text}')
        code(dsl_cell.strip())
        for c in py_cells:
            code(c)
        md(after)
    code('%prompt')
    md('## What this example shows\n\n' + lesson)
    nb = nbf.v4.new_notebook()
    nb['cells'] = cells
    nb['metadata'] = {'kernelspec': {'display_name': 'SolveIt (GPT-5.6)', 'language': 'python', 'name': 'solveit'},
                      'language_info': {'name': 'python'}}
    nbf.write(nb, OUT / file)
    print('wrote', file)


notebook(
    '01_cheap_car.ipynb',
    'A cheap car: the meaning of "cheap" is found, not guessed',
    'Maya says: *"I need a cheap car to get to work. We have two kids."* She bought the used compact.\n\n'
    'She gave no amount for "cheap". An estimate would pick one ("under \\$20k, the average price"). The search instead '
    'looks for a reading of "cheap" in her own information, then in her group\'s, then in the population\'s. It then adds '
    'the library rules her situation triggers, and keeps the combination that satisfies everything and reaches her choice.',
    '''
(problem cheap-car
  (library everyday-v0)
  (context "I need a cheap car to get to work. We have two kids.")
  (person maya
    (fact household-size 4 (source "profile"))
    (fact commute daily (source "said: to get to work"))
    (fact income-bracket "50-60k" (source "profile")))
  (group "households earning 50-60k who bought a car last year" (defined-by income-bracket)
    (fact typical-price 14000 (source "illustrative survey figure")))
  (population "all car buyers"
    (fact typical-price 20000 (source "illustrative survey figure")))
  (options
    (option suv (price 38000) (seats 7) (running-cost high))
    (option minivan (price 12000) (seats 7) (running-cost high))
    (option compact (price 9000) (seats 5) (running-cost low))
    (option sedan (price 15000) (seats 5) (running-cost medium)))
  (statements
    (needs cheap "cheap" (strength hard) (source "said")))
  (choice compact))
''',
    'Maya stated no budget. Which reference will "cheap" be read against first, and which cars will it remove? Which '
    'library rules will her facts trigger?',
    '''
**Read the result.**
- **Reading of "cheap":** she stated no budget, so "cheap" was first read against her group's typical price, \\$14k.
  That removed the SUV and the sedan. Her income bracket is what placed her in that group (the dashed arrow).
- **Rules found in her facts:** her household of four triggered `seat-everyone`, which the minivan and compact both
  pass. Her daily commute triggered `daily-commute-running-cost`, which ranks the compact first.
- **The path:** {income bracket → group price → cheap, household size → seat-everyone, commute → running cost}
  reaches the compact.
- **The second attempt:** reading "cheap" against the population's \\$20k also reaches the compact. Both are good
  answers. The first is more specific; the second uses one fewer fact.
''',
    [
        ('A new fact about Maya',
         'Later she says *"I can spend about \\$10k."* That is a person fact, so the search now tries it before the group figure.',
         '%%dsl result2\n(variant cheap-car\n  (add-fact person (fact budget 10000 (source "said later"))))',
         ['show_trace(result2)\nshow_quality(result2)', 'draw_search(result2)'],
         '**Feedback.** The first attempt now reads "cheap" against her own \\$10k, which leaves only the compact. The path '
         'is at the person level and still reaches her choice. Nothing was estimated or corrected: a new fact entered the '
         'problem space and the search ran again.'),
        ('What if she had bought the SUV?',
         'Same problem, different choice.',
         '%%dsl suv\n(variant cheap-car (choice suv))',
         ['show_trace(suv)\nshow_quality(suv)', "draw_space(suv, suv['attempts'][0])"],
         '**Feedback.** No attempt reaches the SUV, because "cheap" removes it under every reading this problem contains. '
         'That is a valid result: **no path in this problem space**, and the blocking constraint is named. The missing '
         'piece is either another meaning of "cheap" (a low monthly payment) or a fact (a large trade-in). An estimate '
         'would have failed too, without saying why.'),
        ('What if she had bought the minivan?',
         'The minivan is cheap under both readings and seats everyone.',
         '%%dsl van\n(variant cheap-car (choice minivan))',
         ['show_trace(van)', "draw_steps(van, van['attempts'][0])"],
         '**Feedback.** Still no path, for a different reason. The minivan survives every requirement but is **ranked below '
         'the compact** by the running-cost rule her commute triggered. The missing piece is a stated reason to prefer '
         'space ("we carpool"), or a library rule about seven seats for a family of four.'),
    ],
    '''
- **"Cheap" got its meaning from the problem space.** It meant "under \\$14k" because her group's facts and the
  `cheap` meaning give that, not because a number was picked.
- **The rules were found, not supplied.** `seat-everyone` and `daily-commute-running-cost` apply because her facts
  meet their conditions.
- **The record of the search is the reasoning.** It shows every attempt, the level each vague word was read at, and
  what removed or ranked each car.
- **"No path" is informative.** It names the constraint (SUV) or the ranking (minivan) that blocks the choice.
- **For the DSL:** it needs a problem space with person, group and population levels; vague words whose readings
  refer to those levels; rules whose conditions are checked against the space; and a search with this trace
  (Foundation v2.4 §7).
''')

notebook(
    '02_safe_phone.ipynb',
    'A safe phone: weighing a reason against a soft limit',
    'Ana says: *"I like iPhone because it\'s safe, but I don\'t want to spend too much on a phone."* She bought the iPhone.\n\n'
    'Two things pull against each other: a stated reason **for** the iPhone, and a **soft** limit on price ("don\'t want '
    'to"). The library holds two weighing rules, in opposite directions, and the search tries both.',
    '''
(problem safe-phone
  (library everyday-v0)
  (context "I like iPhone because it's safe, but I don't want to spend too much on a phone.")
  (person ana
    (fact age-group "25-34" (source "profile")))
  (group "phone buyers aged 25-34" (defined-by age-group)
    (fact typical-price 600 (source "illustrative survey figure")))
  (population "all phone buyers"
    (fact typical-price 450 (source "illustrative survey figure")))
  (options
    (option iphone (price 1000) (safety high))
    (option android-flagship (price 900) (safety high))
    (option android-mid (price 450) (safety medium)))
  (statements
    (reason-for iphone "it's safe" (source "said"))
    (needs not-too-much "don't want to spend too much" (strength soft) (source "said")))
  (choice iphone))
''',
    'Read against her group\'s typical \\$600, is the iPhone "too much"? If so, what in the library could still let the '
    'search reach it? Note the Android flagship: also safe, and cheaper.',
    '''
**Read the result.**
- **Reading:** against her group's \\$600, both the iPhone and the flagship are "too much".
- **Without a weighing rule** (attempt 1), or with `limit-outweighs-liking` (attempt 3), the soft limit removes the
  iPhone. No path.
- **With `liking-outweighs-soft-limit`** (attempt 2):
  - the iPhone is **kept**, because she gave a reason for it;
  - the flagship is removed, because she gave no reason for it, even though it is also safe and cheaper;
  - `stated-reason-first` then ranks the iPhone above the mid-range phone.
- **The path:** {age group → group price → not-too-much, her stated reason → liking-outweighs-soft-limit,
  stated-reason-first} reaches the iPhone.
''',
    [
        ('A new fact about Ana',
         'Later she says *"my last phone cost \\$1,100."* That is a person fact the `not-too-much` meaning can be read against.',
         '%%dsl result2\n(variant safe-phone\n  (add-fact person (fact last-phone-price 1100 (source "said later"))))',
         ['show_trace(result2)\nshow_quality(result2)', 'draw_space(result2, best(result2))'],
         '**Feedback.** The first attempt now reads "too much" against her own \\$1,100. Nothing is too much, and no '
         'weighing rule is needed: `stated-reason-first` alone reaches the iPhone. The path is shorter and more specific '
         '(person level), and the trace shows exactly which step changed: correction by a fact, as a rerun of the search.'),
        ('What if she had bought the Android flagship?',
         'It is safe and cheaper than the iPhone, but she gave no reason for it.',
         '%%dsl flag\n(variant safe-phone (choice android-flagship))',
         ['show_trace(flag)'],
         '**Feedback.** No path. Under every reading the flagship is "too much", and the weighing rule keeps only options '
         'she gave a reason for. The missing piece is either a statement from her that the flagship\'s safety matters, or '
         'a library rule "a stated reason extends to options with the same quality". Whether that rule belongs in the '
         'library is a design question this example makes concrete.'),
    ],
    '''
- **Weighing is part of the search.** Both weighing rules exist in the library. The search tries each and keeps the
  one that reaches the choice, and the trace records that it was needed.
- **A stated reason is a fact with a scope.** It supports the iPhone, not every safe phone. The flagship case shows
  what that scope decides.
- **A new fact shortens the path.** With her own price reference, the weighing rule is no longer needed.
- **For the DSL:** it needs reasons for and against as facts, soft versus hard limits, and weighing rules the search
  can try. DSL v0.2 stored the same sentence's reasons but could not use them to reach a choice
  (`design/foundation/v2.3/phone-v0.2-run.json`).
''')

notebook(
    '03_leave_job.ipynb',
    'Leaving a job: "a large pay cut" read from the most specific information',
    'Sam says: *"I might leave my job. Growth matters, but I can\'t afford a large pay cut."* Later Sam accepted offer X.\n\n'
    'This is the project\'s original illustration (Foundation v1.0 §2), now as a search. "Large" is vague, and "can\'t '
    'afford" makes it a **hard** limit. Sam\'s profile holds a fact that bears on it, and the search should use that '
    'before anything general.',
    '''
(problem leave-job
  (library everyday-v0)
  (context "I might leave my job. Growth matters, but I can't afford a large pay cut.")
  (person sam
    (fact priority growth (source "said: growth matters"))
    (fact affordable-cut 15 (source "profile: expenses are 85% of take-home pay")))
  (group "people who changed jobs for growth" (defined-by priority)
    (fact typical-accepted-cut 10 (source "illustrative survey figure")))
  (population "all job changers"
    (fact typical-accepted-cut 5 (source "illustrative survey figure")))
  (options
    (option stay (pay-cut 0) (growth low))
    (option offer-x (pay-cut 10) (growth high))
    (option offer-y (pay-cut 30) (growth high))
    (option offer-z (pay-cut -5) (growth medium)))
  (statements
    (needs not-a-large-pay-cut "can't afford a large pay cut" (strength hard) (source "said")))
  (choice offer-x))
''',
    'Sam\'s own profile says a cut up to 15% is affordable. Which offers survive that reading, and which does the stated '
    'priority pick? What happens if the search has to fall back on the population figure of 5%?',
    '''
**Read the result.**
- **Reading:** Sam's own affordable cut of 15% is the most specific reading, so it is tried first. It removes offer Y
  (30%).
- **Rule found in Sam's facts:** Sam's stated priority, growth, triggers `stated-priority-first`, which ranks offer X
  (growth high) above staying and above offer Z.
- **The path:** {affordable cut → not-a-large-pay-cut, priority → stated-priority-first} reaches offer X.
- **Other attempts:** the group reading (10%) also reaches offer X, since exactly 10% passes. The population reading
  (5%) removes offer X. **The choice depends on which level "large" is read at**, and the most specific level
  explains it.
''',
    [
        ('Without Sam\'s affordability fact',
         'Remove the profile fact and search again.',
         '%%dsl result2\n(variant leave-job (remove-fact person affordable-cut))',
         ['show_trace(result2)\nshow_quality(result2)', 'draw_search(result2)'],
         '**Feedback.** The search now starts at the group level (10%), which still reaches offer X, by a less specific '
         'path. If the group figure were missing too, only the population\'s 5% would remain, and offer X would have no '
         'path. Specific information is what makes the choice explainable, which is why the search asks about the person '
         'first.'),
        ('What if Sam had taken offer Y (a 30% cut)?',
         'Same problem, different choice.',
         '%%dsl y\n(variant leave-job (choice offer-y))',
         ['show_trace(y)', "draw_steps(y, y['attempts'][0])"],
         '**Feedback.** No path. "Can\'t afford a large pay cut" is a **hard** limit, and 30% exceeds every reading in the '
         'problem. The search does not weaken a hard limit, and no weighing rule applies to it. The missing piece is a fact '
         'that changes affordability (savings, a partner\'s income) or evidence that "can\'t afford" was not meant '
         'literally.'),
    ],
    '''
- **The same vague word gives different answers at different levels.** "Large" is 15%, 10% or 5% depending on whose
  information it is read against. Searching the person first is what makes the result specific to Sam.
- **Hard and soft limits differ in search.** "Can't afford" cannot be weighed away; "don't want to" (the phone
  example) can.
- **This is the v1.0 illustration carried forward.** There the representation had to leave "large" unresolved.
  Here the search resolves it from Sam's own information and states which fact did it.
- **For the DSL:** it needs readings of vague words tied to levels of information, hard and soft limits, and a
  preference rule driven by a stated priority.
''')
