---
name: decision-library-update
description: >-
  Maintain the shared rule library of functional-v0.1 (lib/representation/functional-v0.1/library/): turn gaps
  that recur across many extracted decisions, from any domain, into candidate general predicates and rules, check
  that each is
  functional (names no domain, person or situation; applies in another domain; small and composable), get Norman's
  review, release a new library version, and measure its effect on decisions already extracted. Use when asked to
  maintain or release this legacy shared library. New scoped candidate discovery uses decision-rule-stage;
  staged theory registration does not release a shared library. Never used inside extraction.
metadata:
  version: "1.1"
---

# Updating the shared rule library

This skill governs explicit legacy shared-library maintenance. For new discovery use
[decision-rule-stage](../decision-rule-stage/SKILL.md) and
[decision-evaluation-stage](../decision-evaluation-stage/SKILL.md). The rule stage reuses only
the semantic checklist, with its stated overrides. A case-local hypothesis need not meet the
legacy recurrence threshold; admission requires current scoped evidence and independent checks.
Historical in-place release and human review instructions below do not apply to run-local
`theory.json` registration, which the two-loop controller manages without library mutation.

The rules are **functional**: each states something that holds in many situations, so it is shared by every
program. Extraction never writes rules (`decision-pipeline`). This skill is the only way rules change, and it
works from evidence gathered across many decisions, never from one.

Design: `design/functional-v0.1/NOTE.md`, the "Library maintenance" section. Runtime and libraries:
`lib/representation/functional-v0.1/`.

## Hard rules

1. **Outcome-blind.** Work from gaps, blocked needs and the person's words. Never read what anyone finally did,
   and never write a rule to make a particular decision's statement of the choice come out.
2. **Recurrence.** A candidate answers a gap raised in **at least 3 decisions**. A gap seen once is recorded and
   left for later.
3. **Change the current library in place** (Norman, 2026-09-30: "Don't create a new version/sub-version every time
   to solve a problem"; "Any progress should be reflected in notebooks, instead of creating a new version"). Edit
   the current files (`lib/representation/functional-v0.5/library/`). Record each change in a dated section of
   `design/functional-v0.5/DESIGN.md`, and show it in a **new** notebook in
   `learning/notebooks/decision-dsl/functional-v0.5/`. Existing notebooks are never updated ("Don't update the
   existing notebooks, add a new one"). Git keeps the history.
4. **Norman reviews every candidate before release.** Present the candidates; do not release them on your own.
5. **Conclusions with content, and no weighing** (Norman, 2026-09-29: "There should not use anything like 'reason
   for', or 'reason against'"). A rule concludes what follows from what it reads: "wants that goal served", "will not
   take this option", "cannot pay for it". It never concludes a generic pro or con. No rule weighs one chain against
   another. Competing chains may both hold; the person's statement settles between them, and then the pipeline
   manager, who records why.

## The rule checklist (quality and MECE)

Run it on every library change, and on the whole library after each pilot. Items marked (auto) are reported by
`python3 lib/representation/functional-v0.5/check_library.py general-v11 --fired <run>/results.jsonl`. The rest are
checked by reading, and the result is recorded in the design note.

**A. Each rule is sound on its own**
1. (auto) **Functional:** the rule names no domain, person or scenario, and has an `elsewhere` showing it in another
   domain.
2. **Content, not tallies:** it concludes something with meaning ("will not take", "wants served", "cannot pay"),
   never a pro, a con or a score, and it weighs nothing.
3. **One step:** it adds one conclusion, from the fewest conditions that make it true. A condition it does not need
   is removed.
4. **Says what it does:** its `says` is true of its `when` and `then`, and reads as a general claim a person could
   dispute.
5. **Sourced:** it cites the cases that motivated it (at least 3, or Norman's request), with their words.
6. (auto) **Choice comes last:** a choose rule reads only derived conclusions and built-ins.

**B. Mutually exclusive: no overlap**
7. (auto) **No subsumption:** no rule fires whenever another fires, with the same conclusion and a superset of its
   conditions. A narrower rule must conclude something the broader one does not, or be removed.
8. **One meaning per conclusion:** two derived predicates do not mean the same thing (for example `kept` and
   `withheld`: one is a preference that can be overcome, the other a state that cannot).
9. (auto) **Renames justified:** a rule that only turns one fact into one conclusion is kept only where it is the
   single entry from one kind of case knowledge into a shared conclusion. Renames between two derived predicates are
   merged.
10. **One path per item:** a single item of case knowledge reaches a given conclusion by one rule, not several
    parallel ones.

**C. Collectively exhaustive: no gap**
11. (auto) **Every predicate is read:** each person predicate is read by some rule or constraint. Otherwise it gets
    a rule, or it is removed from the vocabulary (Norman: "anything in the program should be usable by chains").
12. (auto) **Every conclusion is used:** each derived predicate is concluded by some rule and read by some rule or
    choice.
13. (auto) **Every kind has readers:** event, state, belief, preference, habit and bias are each read by at least
    one rule.
14. **Every option is reachable** both by support (a choose rule) and by elimination (`the-one-they-would-take`),
    and each layer of a chain (what the person can pay, what they want served, what the options are to them, what
    they will not take, the choice) has rules.
15. **Counterparts:** where the decision admits both directions, a reason toward an option has a counterpart away
    from it (believes it works ↔ doubts it works; gave before ↔ stopped giving; wants a goal served ↔ puts another
    goal first). A missing counterpart is a gap or a stated exception.
16. **Recurring gaps answered:** every gap raised in 3 or more decisions of the latest run is answered by a rule or
    predicate, or declined with the reason recorded.

**D. Behaviour**
17. (auto) **Every rule fires somewhere:** in a conformance test or a recorded decision. Rules that fired in no
    decision of the latest run are listed. A rule that never fires across pilots is reviewed for removal.
18. (auto) **Stratified:** no cycle through `(no ...)`, and the runtime loads the library.
19. (auto, functional-v0.6) **Typed:** every predicate declares its argument types, `(args agent option goal resource
    property amount topic ...)`, and no rule or concept uses a variable as two different types. The runtime rejects a
    library that does. A substituted condition must have the same signature, and a substitution must not leave an
    exception `(no (D ...))` that only the replaced predicate could conclude (Norman, 2026-10-02; notebook
    `functional-v0.6/03_argument_types.ipynb`).

## Candidates from the discovery engine (functional-v0.6)

In v0.6, candidates also come from `learning/notebooks/decision-dsl/functional-v0.6/discover.py`: rule extensions and
concepts, each scored for explanatory gain, reuse, accuracy, complexity and redundancy. An accepted candidate goes into
`discovered-v1` with its scores, marked for Norman's review, and its `elsewhere` must still be written for another
domain on review. Run the checklist above on it, and report its held-out result next to its discovery score. A
candidate that helps the discovery set but contradicts statements on held-out decisions is rejected.

## Step 1: collect the gaps

Collect every gap record (`{"function", "kind": "predicate"|"rule", "note"}`) and every blocked need
(`blocked_rules[].needs`) from the extracted decisions, with each run's results. Group them by **what is missing**,
not by the words used. "I can only put in a little this month" and "I have some spare, not much" are one gap: how
much of a resource is free to spend.

For each group, record:
- a name;
- the decisions that raised it, with ids;
- two or three quotes of the person's words;
- whether it is a missing **predicate** (the situation cannot be stated) or a missing **rule** (it can be stated,
  but nothing follows from it).

Also look for **one-way rules**: a person predicate that the rules read in only one direction when people's words
use it in both. Example: a rule reads "already does this regularly" only as "the need is already met", while other
people give the same fact as a reason to do it again. The fix is usually a more precise predicate (for example, the
person *says* it is covered), or a second rule with a distinguishing condition. Deleting the evidence is never the
fix.

**Missing words are gaps too.** When extraction could not state a fact or preference at all, because no predicate
says it, that is a `predicate` gap. It may be filled by a predicate alone, with no rule: facts are recorded whether
or not a rule reads them.

## Step 2: write candidates

For each group with 3 or more decisions, write the smallest set of predicates and rules that carries it. A group
that is only a missing word needs only a predicate.

**Layers.** Put each entry at the most general layer where it holds:
- the global library for rules (`general-vN`);
- a domain library (`(extends general-vN)`) for knowledge universal within a domain;
- a scenario library for one task's options and world facts.

**Predicates** go in `(predicate NAME ARITY person|world|derived|statement [(category C)] (says "..."))`. Every
person predicate declares its category: event, state, belief, preference, habit or bias. A `statement` predicate
is never read by rules. What contradicts it is declared with
`(conflicts (STATEMENT ...) (PRED ...) [(when WORLD-ATOM ...)])`.
- `person` is what extraction can state from someone's words, and is open world.
- `world` covers options and general knowledge, and is closed world.
- `derived` is what only rules conclude.

A new person predicate must be something a person's words can state directly, and it must be as general as the
rules: `(considers person ?option)`, not `(considers-two-dollars person)`. If it can only be inferred, it is
derived, and a rule has to conclude it.

**Rules** go in `(rule NAME (says "...") (source "...") (elsewhere "...") (when ...) (then ...))`. A rule must:

| Test | Meaning | Checked by |
|---|---|---|
| names no domain, person or situation | only variables, declared predicates and the library's `constants` | runtime, and `check_library.py` |
| applies elsewhere | `(elsewhere "...")` gives a decision in a **different domain** where it holds, for example a purchase, a job or volunteering, stated concretely | `check_library.py` requires it; you judge whether it is really another domain |
| is small | one conclusion; conditions only for what that conclusion needs | review |
| composes | an `add` rule concludes a derived fact. A `choose` rule reads **only derived predicates and built-ins**, so that every chain has at least one step before the choice | `check_library.py` |
| reads its facts both ways where the words do | see one-way rules above | review |
| has a source | `(source "gap group NAME: the run and decision ids that raised it")` | runtime |

**Check the candidate against its decisions by hand before anything runs.** For two or three of the decisions in
the group, write the facts the person's words would give. Then trace which chain the new rules would add. If the
chain needs a fact the words do not state, the rule is wrong, or its predicate is.

## Step 3: review with Norman

Present one table per candidate:
- the gap group, with its decisions and quotes;
- the predicates and rules;
- the `elsewhere` example;
- the hand-traced chain on one decision;
- what the candidate would change: which chains appear, and which disappear.

Release only what he approves. Record the rejected candidates in the changelog, with the reason.

## Step 4: release

1. Copy the current library to `library/general-vN+1.dsl`, and add the approved entries. The header comment says
   what changed and why.
2. Add an entry to `library/CHANGES.md`: version, date, each added or changed entry with its gap group and
   decisions, and the rejected candidates.
3. Run:
   ```sh
   python3 lib/representation/functional-v0.1/check_library.py general-vN+1
   python3 lib/representation/functional-v0.1/tests/run_tests.py
   ```
   Both must pass. A declared person predicate that no rule reads is reported as a warning. Fix it, or note why
   it stays.

## Step 5: measure the effect on decisions already extracted

Rerun the earlier decisions' programs with `(uses general-vN+1)`, without re-extracting, and compare with
`general-vN`. Report:
- decisions reaching any option;
- ties;
- targets reproduced;
- rules that now fire, and rules that still never fire;
- chains that **changed direction**. List these one by one: a new rule that flips earlier chains must be justified
  by the person's words, not by the tally.

New **predicates** need re-extraction, because the old records could not state them. List the decisions whose gaps
named the new predicate. Re-extract those with the current instructions, which include the new library. Report
them separately from the unchanged programs.

None of this reads an outcome. Scoring against what people actually did is a separate, pre-registered test on
decisions the library was not built from.
