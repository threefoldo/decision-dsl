# Foundation v2.3: the DSL is for uncertainty, and estimating is the main reasoning task

2026-09-25 · supersedes [v2.2](../../../FOUNDATION-v2.2.md) · snapshot [v2.3](../../../FOUNDATION-v2.3.md)

## User-defined change

The following was said in the Claude Code conversation, after v2.1 was written. The first quote
is also the basis of Codex's [v2.2](../v2.2/RULE-SOURCES.md), written in parallel at 07:43.

- "If the answer is easy to verify, that means a lot. Only the answer is correct, then we can
  evaluate the quality of the program … A program cannot generate facts and rules on the fly, but
  combine existing facts and rules."
- "A decision or a choice, usually means many 'good' choices … if the choice can be represented by
  numbers only, we consider that's a solved problem, out of the scope."
- "The core is about representation … a general program cannot represent a vague problem: I like
  iPhone because it's safe, but I don't want spend too much on a phone."
- "If the problem can be represented in numbers, use Racket directly, no need to use DSL. DSL is
  designed for uncertainty. If a number is needed, 'spend too much', the number can be estimated,
  and corrected later by a fact. If the program has nothing this person, it should use common sense
  to select a number, such as the average phone price. That 'guessing' is the main task of
  reasoning."

## Changes from v2.1 and v2.2

v2.2 (Codex) restricted rules to a declared library and supplied preferences. That is kept here.
It also kept v2.1's build/check split; this release replaces that with the gate and quality review.

| Topic | v2.1 | v2.3 |
|---|---|---|
| Scope | Any decision with repeated observations | Decisions with uncertainty and vague terms; exact numerical problems go to Racket |
| What the program combines | Context facts, preferences, library or hypothesized rules | Stated facts and library rules, which are never invented, plus estimates |
| Missing values | Hypotheses, or a check set | Estimates from the best source (person, then context, then common sense), corrected by later facts |
| Correctness | Check set withheld from construction, versus baselines | Gate: reaches the choice through a valid combination; then quality (§5) |
| Main reasoning task | Not named | Estimating what vague terms need, and correcting it |
| First milestone | One Psych-101 task, split into build and check trials | Language work: estimates, combining reasons, revision (§6) |

v2.1's check-set idea survives in a weaker form: estimates are fixed before looking at the choice,
so the choice can fail to be reached, and later facts test the estimates.

## Evidence used

- `phone-v0.2.dsl` and `phone-v0.2-run.json` in this folder hold the example sentence written in
  DSL v0.2, with its actual run. The iPhone price and "too much" are unknown numbers, so the price
  comparison returns unknown and the resolver reaches no choice. The belief and the reasons for and
  against are kept.
- The [evaluation pilot](../../evaluation-pilot/v0.1/PILOT-REPORT.md) supplies the related language
  gaps.

## Alignment still needed

`EVALUATION.md` and `DESIGN.md` describe v2.2 (Codex aligned them). This release does not edit them. No notebook,
inventory, runtime, grammar, data or experiment file was changed.

## Release incident

The first write of this release used the file name `FOUNDATION-v2.2.md` and overwrote Codex's v2.2,
which had been adopted minutes earlier, along with its `MANIFEST.json`, and reset `FOUNDATION.md`.
Codex's v2.2 was rebuilt byte-for-byte by replaying its recorded script and patch (Codex session
log, entries 6820 and 6849) against the unchanged v2.1. Its manifest was regenerated with its
recorded manifest code. This release was then renumbered 2.3.
