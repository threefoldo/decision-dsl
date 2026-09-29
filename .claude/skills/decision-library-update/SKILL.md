---
name: decision-library-update
description: >-
  Maintain the shared rule library of functional-v0.1 (lib/representation/functional-v0.1/library/): turn gaps
  that recur across many extracted decisions into candidate general predicates and rules, check that each is
  functional (names no domain, person or situation; applies in another domain; small and composable), get Norman's
  review, release a new library version, and measure its effect on decisions already extracted. Use when asked to
  "update the library", "add rules", "library maintenance", "fix the gaps", or after a pilot reports recurring
  gaps. Never used inside extraction.
---

# Updating the shared rule library

The rules are **functional**: each states something that holds in many situations, so it is shared by every
program. Extraction never writes rules (`decision-pipeline`). This skill is the only way rules change, and it
works from evidence gathered across many decisions, never from one.

Design: `design/functional-v0.1/NOTE.md`, the "Library maintenance" section. Runtime and libraries:
`lib/representation/functional-v0.1/`.

## Hard rules

1. **Outcome-blind.** Work from gaps, blocked needs and the person's words. Never read what anyone finally did,
   and never write a rule to make a particular conversation's target come out.
2. **Recurrence.** A candidate answers a gap raised in **at least 3 decisions**. A gap seen once is recorded and
   left for later.
3. **A released version is never edited.** A change is a new file, `general-vN+1.dsl`. Earlier versions stay
   runnable, because programs and results name the version they used.
4. **Norman reviews every candidate before release.** Present the candidates; do not release them on your own.

## Step 1: collect the gaps

Collect every gap record (`{"function", "kind": "predicate"|"rule", "note"}`) and every blocked need
(`blocked_rules[].needs`) from the extracted decisions, for example a pilot's `data/outputs/` and
`data/results.jsonl`. Group them by **what is missing**, not by the words used. "A small amount is enough" and
"spare money, not much" are one gap: how much of a resource is free to spend.

For each group, record:
- a name;
- the decisions that raised it, with ids;
- two or three quotes of the person's words;
- whether it is a missing **predicate** (the situation cannot be stated) or a missing **rule** (it can be stated,
  but nothing follows from it).

Also look for **one-way rules**: a person predicate that the rules read in only one direction when the words use
it in both. Example: `already-covered` reads regular giving as "need already met", while several people gave it as
a reason to give again. The fix is usually a more precise predicate, or a second rule with a distinguishing
condition. Deleting the evidence is never the fix.

## Step 2: write candidates

For each group with 3 or more decisions, write the smallest set of predicates and rules that carries it.

**Predicates** go in `(predicate NAME ARITY person|world|derived (says "..."))`.
- `person` is what extraction can state from someone's words, and is open world.
- `world` covers options and general knowledge, and is closed world.
- `derived` is what only rules conclude.

A new person predicate must be something a person's words can state directly. If it can only be inferred, it is
derived, and a rule has to conclude it.

**Rules** go in `(rule NAME (says "...") (source "...") (elsewhere "...") (when ...) (then ...))`. A rule must:

| Test | Meaning | Checked by |
|---|---|---|
| names no domain, person or situation | only variables, declared predicates and the library's `constants` | runtime, and `check_library.py` |
| applies elsewhere | `(elsewhere "...")` gives a decision in a **different domain** where it holds, for example a purchase, a job or volunteering, stated concretely | `check_library.py` requires it; you judge whether it is really another domain |
| is small | one conclusion; conditions only for what that conclusion needs | review |
| composes | an `add` rule concludes a derived fact. A `choose` rule reads **only derived predicates and built-ins**, so that every chain has at least one step before the choice | `check_library.py` |
| reads its facts both ways where the words do | see one-way rules above | review |
| has a source | `(source "gap group NAME, pilot-01: 4385, 6831, …")` | runtime |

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
