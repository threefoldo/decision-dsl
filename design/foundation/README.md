# Foundation versions

The foundation defines Decision DSL's purpose, source boundary, and acceptance criteria. The
[current document](../../FOUNDATION.md) points to the adopted release. Its version is independent
of the grammar and library versions.

| Foundation | Date | Source scope | Status |
|---|---|---|---|
| [v1.0](../../FOUNDATION-v1.0.md) | 2026-09-22 | [local-literature-v1](../../learning/reference/LOCAL-LITERATURE-v1.json) | Adopted; immutable snapshot |

Foundation v1.0 records these commitments:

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

## Release records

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
