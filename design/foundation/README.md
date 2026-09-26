# Foundation versions

The foundation defines Decision DSL's purpose, source boundary, and acceptance criteria. The
[current document](../../FOUNDATION.md) points to the adopted release. Its version is independent
of the grammar and library versions.

| Foundation | Date | Source scope | Status |
|---|---|---|---|
| [v2.4](../../FOUNDATION-v2.4.md) | 2026-09-25 | [local-literature-v1](../../learning/reference/LOCAL-LITERATURE-v1.json) | Current: DSL for uncertainty; reasoning is search for a combination that satisfies every constraint |
| [v2.3](../../FOUNDATION-v2.3.md) | 2026-09-25 | [local-literature-v1](../../learning/reference/LOCAL-LITERATURE-v1.json) | Superseded by v2.4: DSL for uncertainty; combine stated facts, library rules and estimates |
| [v2.2](../../FOUNDATION-v2.2.md) | 2026-09-25 | [local-literature-v1](../../learning/reference/LOCAL-LITERATURE-v1.json) | Superseded by v2.3: select and compose library rules and supplied preferences; retain withheld-result checks |
| [v2.1](../../FOUNDATION-v2.1.md) | 2026-09-25 | [local-literature-v1](../../learning/reference/LOCAL-LITERATURE-v1.json) | Historical; result-based evaluation, amended by v2.2 |
| [v2.0](../../FOUNDATION-v2.0.md) | 2026-09-25 | [local-literature-v1](../../learning/reference/LOCAL-LITERATURE-v1.json) | Superseded by v2.1; immutable snapshot |
| [v1.0](../../FOUNDATION-v1.0.md) | 2026-09-22 | [local-literature-v1](../../learning/reference/LOCAL-LITERATURE-v1.json) | Historical; immutable snapshot |

## Current release: v2.4

The DSL is for decisions stated with uncertainty and vague terms; exact numerical problems are
written in Racket. The main reasoning task is **search**. The program explores the person's
information, their group's information, library rules and the options, and finds a combination
that already exists there, satisfies every constraint and reaches the choice. A vague term such as
"a cheap car" gets its meaning from the combination found; it is never guessed up front. "No path
found" is a valid result, reported with the blocking constraint.

See the [change rationale](v2.4/CHANGES.md) and [manifest](v2.4/MANIFEST.json). `EVALUATION.md`
and `DESIGN.md` still follow v2.2 and need alignment.

## Previous release: v2.3

Exact numerical problems are written in Racket; the DSL is for decisions stated with uncertainty
and vague terms ("I like iPhone because it's safe, but I don't want to spend too much"). A program
reaches the person's choice by combining stated facts and existing library rules, never invented
ones (kept from v2.2), plus **estimates** for what vague terms need. An estimate comes from the
person, the context or common sense, and a later fact corrects it. Estimating is the main
reasoning task. The build/check split of v2.1 and v2.2 is replaced by a gate (the choice is
reached) followed by a quality review.

See the [change rationale](v2.3/CHANGES.md) and [manifest](v2.3/MANIFEST.json). `EVALUATION.md`
and `DESIGN.md` still follow v2.2 and need alignment.

## Previous release: v2.2

The generator selects, binds and composes existing library entries and supplied personal
preferences. It cannot invent a rule, threshold or personal preference to fit the answer.
Freeze rule sources, parameter choices and composition limits before reconstruction; report
missing entries or bindings as gaps. V2.1's build/check distinction remains in force.

The [rule-source requirement and corrected apartment example](v2.2/RULE-SOURCES.md),
[manifest](v2.2/MANIFEST.json) and [verification](v2.2/VERIFICATION.json) record the amendment.
Active design and evaluation guidance now follow v2.2; no runtime or experiment is changed.

## Previous release: v2.1

Keeps v2.0's task: from context and selection, find a DSL program, using any combination of
facts, preferences and rules, that runs to the selection. Adds the correctness test. A frozen
program is run on a **check set** of decisions it was not built from, and it must beat two
baselines there. A match on the case used to build it counts as fit only. In the pilot, 60 of 120
one-comparison programs fit the book's TD-P195 answer, and none survived ten further cases.

See the [change rationale](v2.1/CHANGES.md) and [manifest](v2.1/MANIFEST.json). Their alignment
pending record describes that release; v2.2 completes active-guidance alignment.

## Previous release: v2.0

Generate an executable hypothesis about the concepts and rules that could produce an observed
selection in its context. The generator may see the selection; the runtime must derive it from
the context and declared assumptions. Missing reasoning can be hypothesized without being falsely
recorded as evidence. Choice fit, plausibility and additional predictive evidence remain separate.

The [pivot rationale](v2.0/PIVOT.md), [manifest](v2.0/MANIFEST.json) and
[verification](v2.0/VERIFICATION.json) record the direction, document alignment and preserved files.
No new grammar or experiment result is released by this foundation update.

## Historical release: v1.0

Foundation v1.0 recorded these commitments for its source-representation objective:

- Decision accounts start from text, with their extent determined by what the text supplies.
- Compression preserves the major concepts, relations, reasoning rules, and essential qualifications.
  Dimensions, properties, and domains carry meaning and applicable operations.
- LLM back-translation uses the DSL and declared definitions without the original text; its result
  is compared with the source afterward. When the source supplies reasoning and a conclusion,
  execution must reproduce that conclusion by exercising the represented reasoning.
- The current boundary is the fixed collection of local literature. Complete concept and problem
  inventories are still needed; the eventual coverage target is every in-scope requirement.
- The first milestone defines meanings, relationships, and operation contracts. Defined contracts,
  implemented operations, and demonstrated coverage remain separate claims.
- Local execution, replay, and debugging matter now. Research-community adoption and external
  interchange are deferred. The LLM/Jev–DSL architecture remains open.

The full snapshot is authoritative; this list is a reading aid. v1.0 makes no new claim of measured
compression, improved AI reliability, full literature coverage, or recovery of human mechanisms.

## V1.0 release records

The [manifest](v1.0/MANIFEST.json) pins the foundation snapshot and unchanged literature manifest.
The [alignment review](v1.0/DOCUMENT-ALIGNMENT.md) classifies all 67 existing Markdown documents
and explains the scope corrections. Its [machine-readable register](v1.0/DOCUMENT-ALIGNMENT.json)
records the documents' before/after hashes. The [verification record](v1.0/VERIFICATION.json)
reports file preservation and documentation checks, without rerunning experiments.

Historical plans and results keep their original meanings and verdicts. Versioned grammar
specifications describe that version's behavior, even when it does not satisfy the foundation.
Source guides support interpretation without becoming complete acceptance inventories. Imported
factory mechanisms apply only to rounds that adopt them.

## Changing the foundation

Publish a new numbered snapshot when changing the adopted foundation, record the reason and
changed commitments, and update the current document and active guidance. Do not overwrite an
older snapshot or retrospectively change an experiment's acceptance rules. Literature additions
also require a new source-scope snapshot; adding files alone does not expand an existing evaluation.

Each future evaluation records its foundation version, source-scope version, frozen requirement
inventory, and grammar/library versions. A source-scope version is not a completed requirement
inventory. Evaluation records must state their actual evidence and remaining gaps.
