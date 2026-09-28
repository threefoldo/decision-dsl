# Learn the decision search DSL, grammar v0.4

Eight lessons. Each starts from one concrete case with its numbers, then shows the program, a prediction question,
the run, why the result follows, experiments, diagnosis and transfer questions, an edit to try, and worked answers.
Start with [01](01_facts_and_a_rule.ipynb); every lesson also runs on its own.

| # | Lesson | The case | What it teaches |
|---|---|---|---|
| 01 | [A program states facts; a library rule decides](01_facts_and_a_rule.ipynb) | apple, pear, hammer | `options`, `thing`, `try`; a rule's arithmetic (10, 10, 6) |
| 02 | [Several rules: the order of `try` is a claim](02_rules_and_policies.ipynb) | snowman, ottoman, remote control (batch-02 sample 01) | answer policies; ties; conflicts |
| 03 | [A vague word gets its meaning from the library](03_vague_words.ipynb) | Maya's "cheap car" | named readings; `reads … as …`; why programs can't write readings |
| 04 | [Missing evidence is not a "no"](04_missing_evidence.ipynb) | no budget, \$8,000, \$10,000 | unknown, no answer, not applicable; skipped rules named |
| 05 | [Search: which combinations reach what she chose?](05_search.ipynb) | compact, SUV | `explain`; explained / unresolved / no path; alternative hypotheses |
| 06 | [Events: a rule sees only the past](06_events_and_replay.ipynb) | 14 card draws | `events`, replay to choose a rule, ties, rejected overlap |
| 07 | [Scales and relations: mirror by position](07_scales_and_relations.ipynb) | "I seldom / often feel blue" | `on-scale`, `mirror`, declared relations, checks, the `if` policy |
| 08 | [Groups: the most detailed first, and conflicts reported](08_groups_and_conflicts.ipynb) | a 2020 vote | `most-people-like-me` threshold; `most-detailed-group-first` |

**How the notebooks work.** Use the SolveIt (GPT-5.6) kernel. A cell that starts with `%%dsl NAME` holds only DSL and
runs in Racket ([`lib/representation/search-v0.4`](../../../../lib/representation/search-v0.4/GRAMMAR.md)); the result
is kept as `NAME`. Python cells only display (`show(NAME)`). `%%check_understanding` checks answers offline against
`questions.json`. A rejected program is shown with its reason: several lessons are about rejection.

**Files.** `tutorial.py` (notebook commands), `make_tutorial.py` (builds the lessons and `questions.json`; rebuilding
overwrites edits), `data/cards.json` (lesson 06).

**What the examples are.** Lesson 02 uses a real triplet and group counts from Psych-101 (batch 02); lesson 08 is
modelled on GSS figures. The rest are authored for teaching. Every number in the lesson text was checked against the
interpreter's output. The library `everyday-v4` is illustrative: its sources say where each entry came from, and none
is yet drawn from the three books.

**Two v0.4 limits you may notice.** Shares print to one decimal (34 of 36 shows as 0.9, lesson 02). A replay range
written backwards (`trials 5 to 0`) is not rejected. Both are listed in the grammar's known issues for the next
version; no lesson depends on them.
