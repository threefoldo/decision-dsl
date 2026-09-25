# Review of the DSL evaluation design

Second review, 2026-09-24. Compared against Foundation v1.0 (`FOUNDATION.md`, unchanged since
the first review), inventory v0.6 and the v0.2 chapter coverage study. Same-author review (Claude);
no independent reviewer. The first review (2026-09-23) was based on inventory v0.4.

## What changed since the first review

| | v0.4 (first review) | v0.6 (now) |
|---|---:|---:|
| Chapters read and extracted | 6 of 47 | **47 of 47** |
| Problem records | 163 | **648** |
| Concept records | 114 | **343** |
| Records with any evaluation result | 0 | **0** |
| Source issues recorded (ambiguous premise, number mismatch, …) | 9 (in v0.5) | 65 |
| Other reading units still unread | 29 | 29 (27 not started) |

In the first review I projected about 1,070 problem records and 780 concept records. The real
counts are 648 and 343, because the later chapters produced fewer records than the first six
(DQ chapters 5–16 average 4 problem records each; DQ chapters 1–4 average 10). The evaluation
rules in `FOUNDATION.md` did not change. **None of the first review's eight findings has been
addressed yet.** Five are now concrete enough to measure, below.

## One record walked end to end: TD-P195

This record shows what the inventory gives the evaluation, and what it leaves out.

- **Givens:** two diseases, prior .8 and .2. Test T is positive for disease 1 with rate .9 and
  for disease 2 with rate .2. Test S is positive for disease 2 with rate .9 and for disease 1
  with rate .1.
- **Conclusion recorded:** "The source favors the smear despite its nominal positive result
  targeting the less likely disease." Obligation: `required_for_supplied_reasoning`, meaning a
  program must compute this.
- **The calculation, done by me.** Choose whichever disease is more likely after the result.
  - Test T is right about 88% of the time: .72 + .16.
  - Test S is right about 90% of the time: .18 + .72.
  - So S wins, .90 against .88.
- **What the record lacks:** .90, .88 and the rule "choose the more likely disease" appear
  nowhere in it. A program that outputs "S" matches. A program that outputs "S" for the wrong
  reason also matches. So does a program whose calculation gives .85 against .80.
- **The `question` field** reads "A test aimed at the less likely disease can dominate a
  congruent test." That is the answer, not the question. The book's question is "which test
  should be done?"

## Findings, most important first

### 1. Almost every record's `question` field states its answer (new)
In 641 of the 645 full records, `question` is the same text as `title`. The title is written as
the finding: "A test … can dominate …", "Conceptual relations span …". If a program or a
back-translation prompt is built from that field, the answer is already in it. That breaks the
foundation's rule to keep the source conclusion apart from the premises.
**Fix:** before any evaluation, rewrite `question` as the question actually posed, or leave it
empty where the source has none. Keep the finding only in `conclusions`.

### 2. Many calculated conclusions have no number to check against (new)
388 records require that running the program reproduces the source's conclusion. In 163 of
them the givens contain numbers, but in 96 of those the recorded conclusion contains no number
at all (TD-P195 is one). The execution check "output matches the source conclusion" can then
only compare a word such as "S" or "favors".
**Fix:** for every record with numeric givens, write down the expected result and the rule that
produces it (for TD-P195: .90 vs .88, choose the more likely disease). Mark it as the reviewer's
calculation if the book does not print it.

### 3. The results are not fixed categories (new)
The `execution_obligation` field uses **125 different labels**, and 100 of them occur only
once. Examples: `represent_reported_response_without_inventing_individual_rule`,
`representation_and_dominance_check`. The procedure's own verdict categories (full, partial,
missing, source-unresolved) cannot be applied to 125 hand-written labels, and results cannot be
counted per source.
**Fix:** reduce them to a short fixed list, for example: compute and match a stated result ·
compute a result the book leaves unstated · represent without running · keep open or conflicting.
Put the detail in a separate note field.

### 4. The same records design the DSL and accept it (unchanged from the first review)
There are now 648 records and none is held back from the design work. The prompt experiment of
2026-07-28 scored .86 on the tables it was tuned on and .27 on fresh ones. The same thing can
happen here.
**Fix:** choose a withheld set now. The 29 unread reading units are the natural candidates.

### 5. A program can pass the execution check by returning the stated answer (unchanged, now larger)
In the first review this was one example (TD-P18). v0.6 has another: RWC-P34's conclusion
"The authors treat knowledge of these relations as knowledge-what" is marked `required_for_supplied_reasoning`.
Any program that returns that label "computes" it. 242 of the new records carry that same
requirement.
**Fix (unchanged):** delete a stated premise. If the output stays the same, the answer was
copied rather than derived.

### 6. The meaning check is still one sentence per record (unchanged)
Records average 1.07 meaning-check sentences in v0.6, down from 1.42 in v0.4. 749 of the 758
sentences are unique. The back-translation test still has no list of items to mark as kept,
changed, missing or invented.
**Fix (unchanged):** write that list before any program is written, and have a second judge
re-mark a sample.

### 7. Names in the program can carry the meaning (unchanged)
Baron ch.14 still contains `(dimension memory "Installed memory" ...)`. **Fix:** translate a
second copy with names replaced by meaningless tokens, and give a well-known example one changed
premise. The translation should follow the program, not the book.

### 8. Scope decisions, grading and "partial" (unchanged)
All 648 records were extracted and scope-marked by the same assistant, and v0.6's `CHECKS.json`
records `independent_semantic_review: false`. It is still not stated whether "partial" counts as
a pass.

### 9. The test that could show a DSL isn't needed still comes last (unchanged)
The comparison of prose, typed JSON and the DSL still waits for the full inventory. With 648
records ready, a 20-record comparison can run now.

### 10. The seven-step procedure has now been run once: see the pilot
The [evaluation pilot](design/evaluation-pilot/v0.1/PILOT-REPORT.md) ran all seven steps on 12 records.
With names intact, 32 of 66 meaning items came back; with names scrambled, 4 of 66. 10 of the 26
source results were derived; 2 were copied (TD-P08) and 8 cannot be produced in DSL v0.2.
The original finding follows for reference.

#### (original) The seven-step procedure had never run end to end
Findings 1–3 are the kind of problem a pilot run would have found in hours. **Fix:** run all seven
steps on about 10 records (TD-P195 is a good first one) before reviewing the rest of the
inventory.

## What improved
- Every numbered chapter has a full reading. The earlier estimate of the size of the task has
  been replaced by a real count.
- 65 source issues are recorded separately from DSL gaps. An example is a risk-spending table
  whose inputs do not reproduce its totals. The rule "do not silently repair a source error"
  keeps these issues from being counted as DSL failures.
- New records all have reasoning and meaning checks filled in: 0 empty, against 12 empty
  `reasoning` fields in the v0.4 records.
- It still separates the claims (meaning, compression, execution, replay, AI reliability), keeps
  "the decision is unresolved" apart from "the reviewer can't tell yet", and keeps the source
  hidden from the translator.

## How to re-check the numbers
All counts come from `learning/reference/inventory/v0.6/PROBLEMS.json`, with records matched by
`id` against v0.4 and v0.5: equal `question`/`title`, `execution_obligation` labels, a digit in
givens versus conclusions, and meaning-check counts. The TD-P195 calculation uses only the rates
in its `givens`.
