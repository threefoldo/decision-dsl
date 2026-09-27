# Review: search grammar v0.2 and verification batch 01

**2026-09-27 · reviewed checkout `f0c8f16` · review only.**

**Verdict: useful executable search prototype; its `explained` result is not yet a reliable
acceptance verdict for the project's reconstruction task.** The batch reproduces, and moving
measures, meanings and rules into a shared DSL is substantial progress. The main problems concern
admissible meanings, missing evidence, operation contracts and what a reported path establishes.

Reviewed [search-v0.2](../../lib/representation/search-v0.2/GRAMMAR.md), its inherited
[v0.1 contract](../../lib/representation/search-v0.1/GRAMMAR.md), the complete interpreter and
`everyday-v2` library, all ten `programs-v0.2` examples, their notebook explanations and saved
outputs, source-preparation code and the original freeze manifest. This is not a review of the
older `decision-v0.2` package or a new evaluation of batch 02/search-v0.3.

The [diagnostic script](grammar-v0.2-review/probes.rkt) and
[captured results](grammar-v0.2-review/RESULTS.json) preserve executions without editing the
reviewed artifacts. The [companion notebook](../../learning/notebooks/decision-dsl/reviews/01_search_v02_review.ipynb)
makes the important counterexamples editable. Diagnostic mutations below are controls, not new
observations of human behavior or proposed repairs already applied.

## Findings, in priority order

### 1. High: a case can invent the meaning needed to explain its answer

**Ownership: grammar boundary; `overbroad`.**

`reads` checks that a meaning's name exists, but accepts a new expression as its body. Replacing
the cheap-car readings with this is accepted:

```racket
(reads (cheap o) as (is o suv))
```

With the existing purchase rule and unchanged car facts, `explain` reports the SUV as explained.
The candidate's trace is `among: suv; least: suv 2`. Nothing checks that this is an admitted meaning
of cheap. A finite search over a single manufactured reading is still unconstrained reconstruction.

The [parser](../../lib/representation/search-v0.2/search.rkt) at lines 294–298 and the reading
dispatch at 200–208 implement this behavior. The library itself explicitly says its rules are
illustrative and not sourced from the three books; those honest labels should remain.

**Recommended change:** distinguish library authoring from case reconstruction. Case programs
select a versioned reading and bind permitted arguments; they cannot supply arbitrary replacement
expressions. Admit rule definitions, constants, feature weights and priorities separately, with
sources and applicability. Adding a provenance string to an arbitrary body would not close the gap.

### 2. High: missing evidence can become a successful explanation

**Ownership: runtime plus library prerequisites; `contradictory` unknown behavior.**

In a diagnostic copy of sample 08, retain only `compare-income-with-the-middle` and remove
`median-income`. The run still answers `more-or-less-satisfied`, reports status `answers`, and
`explain` marks a successful path. Its trace contains **`d = #f`**.

The missing reference makes the computed difference unavailable. Numeric comparisons return
false, so the library's `otherwise` branch chooses the middle response. Missingness is collected
but [status handling](../../lib/representation/search-v0.2/search.rkt) at lines 250–257 only
reports it when no answer was produced. The rule's `needs` clause checks income but omits the
reference and bracket requirements. Similar risks arise when missing scores are dropped from a
comparison or a fallback chooses the first option without any known score.

**Recommended change:** give unknown, false, inapplicable, invalid and tied results distinct
semantics; propagate necessary unknown operands through comparisons and conditionals. Complete
the rule prerequisites. Strengthening this one `needs` clause is a useful local repair, but cannot
replace correct unknown propagation throughout composition.

A related control uses the car's personal-budget reading with no budget. The candidate correctly
says `unavailable: needs the budget of person`, yet the overall verdict is `no path`. Preserve
missing support separately from a fully evaluated space with no matching result. The current
output means “no successful execution,” not a demonstrated contradiction with the choice.

### 3. High: temporal declarations do not enforce their advertised boundaries

**Ownership: runtime/input validation; `contradictory`.**

Two controls on sample 04 expose this:

- Reverse its event rows while preserving every trial number. With `ordered-by trial` unchanged,
  the trial-21 prediction changes from Q to M. The trace calls **trial 1** the last draw. Parsing
  retains file order; the prefix filter does not sort it, and `latest` takes the last list element.
- Change replay training from trials 11–20 to 21–30, leaving prediction at 21–30. The program is
  accepted and selects a rule using the same answers it claims to predict.

Relevant locations are event loading at 303–311, prefix construction at 332–341 and replay fitting
at 352–359 in [search.rkt](../../lib/representation/search-v0.2/search.rkt).

**Recommended change:** define and enforce event ordering, duplicate/missing event identity and
the relationship between fitting and predicted ranges. Sort by the declared field or explicitly
reject unordered input. Reject future/overlapping training in prediction mode; if reconstruction
uses that information, label its mode and claim accordingly.

The supplied batch uses ordered rows and training 11–20. These controls do not invalidate its
reproduced scores. Its card context files deliberately contain all 30 events, including evaluation
choices. Per-trial runtime access is restricted for the supplied programs; the stronger notebook
claim that the context preparation never reads targets needs that documented exception. A hash
establishes retained contents, not what a human or generator could have inspected before freezing.

### 4. Medium: scale and relation operations exceed their semantic contracts

**Ownership: grammar/library contracts and result validation; `overbroad` / `undefined`.**

On an ordered scale with codes **10, 20, 40**, the related-statement rule mirrors 20 to **30**.
The runtime reports `answers` even though 30 is not an option. The grammar specifies ordered
values with labels, not an interval scale. Arithmetic on stored codes does not establish a valid
ordinal operation. The old operation-bearing concept design already distinguishes these roles.

Two other controls are accepted: an unknown relation `nonsense` is treated as same-meaning and
copies a rating; changing all sample-09 check relations from `opposite-of` to `same-meaning-as`
leaves the checks and answers unchanged. `answered-as-opposites` never reads the check's relation.

**Recommended change:** attach permitted operations to interpreted scales and relations, validate
their operand meanings and result membership, and declare which relations a check accepts.
Ordinal reversal, when licensed, should follow declared order or an explicit mapping. Copying and
reversing self-reports remain modeling hypotheses, not semantic laws about a respondent.

### 5. Medium: validation and traces are weaker than the grammar promises

**Ownership: runtime conformance; `unimplemented` validation and incomplete trace contract.**

This override is accepted and executes normally in sample 01:

```racket
(reads (weight f) as (if #t 1 (misspelled-operation f)))
```

Only the executed branch is checked, contradicting “every … operation … is checked; anything
unknown rejects the program.” Validate the whole expression, including dormant bodies, before
running it. Clause names being checked is not full grammar validation.

Traces now include useful scores and named values. However, sample 09's related-statement rules
return answers with empty traces, and every `uses` list remains empty. The source field, scale,
reading and operand that generated a mirrored answer cannot be recovered from that execution
record. A single supplied reading is also omitted from the candidate's `readings` list; only
words with several readings are listed there.

**Recommended change:** retain stable rule/reading identities and actual operand/result
dependencies for every application, including nested and cached calls. Display prose from that
record. This supports debugging and source checks without requiring every low-level arithmetic
instruction to appear in the learner's view.

### 6. Medium: some notebook explanations strengthen the source or the evidence

**Ownership: source presentation and interpretation; existing grammar changes are not the first repair.**

- **Samples 01–02:** “61 other people” and “67 other people” are actually **61 responses from
  38 people** and **67 responses from 42 people**. The source contains repeated presentations of
  each triplet to some participants; each target also answered twice. The selected first response
  and the counted choices agree with the saved packets, so this does not change the reproduced
  scores. It changes the reference group's unit and effective independence. Record participant
  and trial identity; distinguish response frequencies from person-level frequencies and sample
  unique participants if that is the declared sampling unit. The
  [source audit](grammar-v0.2-review/TRIPLET-SOURCE-AUDIT.json) retains the matching episode IDs.
- **Sample 05:** the displayed instruction says “for 100 trials.” The raw transcript for
  `steingroever2015data/exp1.csv`, participant 362, physical JSONL line 51,888, says **“until you
  are told to stop.”** The shared display function hard-codes the horizon. Preserve the actual
  instruction; a stopping horizon can matter even though the current rules ignore it.
- **Sample 08:** the notebook says “Better lately did not raise satisfaction for this person.”
  There is no previous satisfaction rating. The evidence establishes a miss by the one-step
  rule, not an observed absence of change in satisfaction. Its 2022/2024 comparison population
  is also later than the 2021 response and needs explicit retrospective scope.
- **Sample 09:** “I leave my belongings around” and “I often forget to put things back” are
  modeled as the same meaning. Leaving something deliberately is a counterexample. Similarly,
  disliking attention and not minding being its center are not automatic exact opposites. The
  IPIP codebook labels only 1, 3 and 5; the notebook's description of 4 as “also agree” adds a
  label. Report failure of the declared rating model, rather than concluding that the respondent
  failed to follow the meanings.
- **Samples 01–03:** the seven object features are authored inputs, as the notebooks acknowledge.
  The transcripts supply object names and choices, not those features or equal weights. A match
  does not establish that the feature interpretation is source-grounded or psychologically used.

Repair the source wording and claims in a later authorized notebook revision. Library relations
need their own warrants and counterexamples; do not redesign grammar solely to force these answers.

## What the first batch establishes

All ten current DSL cells match their `programs-v0.2` files. Runs reproduce all **100 rule answers**
and all program answers from v0.1. All **22 entries** in the original freeze manifest still match.
The supplied predictions and searches produce:

| Sample | Target decisions | Exact prediction matches | Targets reached by at least one search candidate | Review of meaning |
|---|---:|---:|---:|---|
| 01 | 1 | 1 | 1 | Features are authored; group counts are 61 responses from 38 people |
| 02 | 1 | 1 | 1 | Same feature limitation; 67 reference responses come from 42 people |
| 03 | 5 | 1 | 1 | Two tied sets contain the observed answer; those are not exact selections |
| 04 | 10 | 8 | 8 | Sequential prefix execution works on this ordered input; repeat-last baseline gets 9 |
| 05 | 10 | 6 | 7 | The extra reachable target may use a different rule; correct the displayed horizon |
| 06 | 1 | 1 | 1 | Group fit; no supplied personal reason for following that group |
| 07 | 1 | 0 | 1 | Prediction is conflict; search reaches Trump through a different group hypothesis |
| 08 | 1 | 0 | 1 | Two rules reach the response; neither establishes the person's actual comparison |
| 09 | 5 | 2 | 3 | Rating mappings are hypotheses; source wording does not establish exact equivalence |
| 10 | 5 | 2 | 3 | Search can use a rule rejected by the prediction's fallback policy |

These are 40 heterogeneous response opportunities, not 40 independent participants or one common
accuracy measure. There are 22 exact prediction matches and 27 targets reached by search; do not
interpret their difference as improved predictive performance.

`explain` searches one listed rule, one supplied group choice and combinations of declared
readings **separately for each target**. It does not search rule compositions, preserve one
participant-wide strategy across trials, or return a standalone reconstructed program. Those are
scope limits, not newly discovered promises broken by the runtime: the grammar explicitly defers
rule combinations. Matching a rule that the prediction policy did not select can be a useful
alternative hypothesis, but it is not execution of that original policy. Label it accordingly.

Retain the separation between prediction and target-guided reconstruction. The latter legitimately
knows the target under v2.4. Its acceptance still requires admissible meanings and evidence. The
grammar's statement that a space reaching every option “explains nothing” is too absolute: report
ambiguity and weak discrimination, then inspect whether particular paths are meaningfully constrained.

## Recommended next revision

Preserve this version and batch. Fix the contract before broadening the library from misses:

1. Restrict reconstruction to admitted readings and bindings; expose rule and preference provenance.
2. Define unknown propagation, typed relation/scale operations and valid result domains.
3. Enforce full-form validation and temporal access boundaries.
4. Make search results distinguish admissible matches, unresolved candidates and evaluated failures;
   retain replayable candidate definitions and their dependency traces.
5. Correct source wording and overstated notebook interpretations separately from grammar changes.

These changes have concrete witnesses across the car, satisfaction, card and rating cases. Full
rule-composition search and the narrative/dialogue profiles remain subsequent design work under
the [first-step dataset contract](DATASET-CONTRACT.md); this three-source batch alone does not
establish support for all eight required profiles.

## Evidence limits and reproduction

Read the relevant parts of the five original Psych-101 transcripts used by samples 01–05;
checked the selected triplet choices and two 30-event card prefixes against raw transcripts;
recounted the two reference triplets' responses and unique participants; read the IPIP item/scale codebook. GSS row extraction and
the IPIP population counts were inspected through source code and saved packets, not independently
recomputed from the full raw tables in this review. No independent blind semantic reading or new
behavioral sample was collected. Source-fidelity conclusions are limited accordingly.

Run the review from the repository root, directing generated artifacts to a temporary directory:

```sh
racket design/search-v2.4/grammar-v0.2-review/probes.rkt "$PWD" /tmp/search-v02-review
```

The script executes the existing Racket interpreters. Its nine mutations preserve failed specimens
and actual outputs; they assert no implementation repair. Unknown branches, out-of-domain ratings
and missing references should fail the intended contract even though this runtime accepts them.
The original programs, notebooks, grammar, libraries, data and historical scores remain unchanged
by this review. No authoring round, grammar migration or library admission was undertaken.
