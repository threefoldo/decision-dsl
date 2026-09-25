# Documentation alignment with Foundation v1.0

Reviewed September 22, 2026. [Foundation v1.0](../../../FOUNDATION-v1.0.md) now governs current
purpose, source scope, and acceptance. The implementation remains DSL v0.2. This review made no
experiment, notebook, data, runtime, grammar, or recorded-result changes.

## Review scope and outcome

All **67 existing Markdown documents**, including hidden notebook checkpoints, were reviewed for
scope and authority, the source-to-DSL contract, milestones, evaluation, and the limits of evidence
claims. **13 documents were updated; 54 were retained.** Source guides and historical documents
were assessed for their role and claims, not re-reviewed for every scientific assertion. Non-Markdown
sources, manifests, notebooks, programs, and data were preserved and checked for byte changes.
The [register](DOCUMENT-ALIGNMENT.json) records every reviewed path, disposition, and before/after hash.

Alignment means active guidance follows v1.0 and historical material is clearly scoped. It does
not mean rewriting an old experiment to use new acceptance criteria. The authority notice in the
foundation and the entry points resolves the older wording retained in protected records.

## Findings and corrections

| Finding | Resolution |
|---|---|
| The foundation had no stable version distinct from the grammar. | Released an immutable v1.0 snapshot and pinned the existing `local-literature-v1` source manifest. DSL v0.2 remains unchanged. |
| Active design principles assumed survey respondents, structured person inputs, and population fitting. | Generalized them to text-derived accounts; retained survey-specific methods as a later application. Source conclusions remain representable, but cannot be hidden resolving inputs. |
| The imported operating model claimed authority over the entire repository and excluded all `learning/` artifacts from evidence. | Limited it to adopting factory lines, under the foundation. Evidence depends on methods, provenance, and review; executing a notebook still does not establish semantic coverage. |
| The historical strategy recommended a next experiment and fixed component architecture. | Added an explicit historical boundary while retaining the original proposal body. The LLM/Jev–DSL architecture remains open. |
| A draft contract, implemented operation, chapter probe, and complete coverage could be mistaken for equivalent accomplishments. | Clarified their different status in active design and reference documents. Later source cases require back-translation and execution when reasoning and a conclusion are supplied. |
| The old chapter report retained a checklist-only boundary and “most” wording. | Preserved the report as an experiment result and identified its scope wording as historical. Current acceptance targets all in-scope requirements across the fixed local collection. |
| Earlier source and candidate reviews used “current” for r10 or a past access state. | Classified them as historical or source-specific evidence; their claims do not redefine the present language or source set. |
| Information-theory wording could imply a current external-interchange criterion. | Used inspectability in the conclusion and explicitly deferred community adoption/interchange. No theorem of LLM incapability or DSL superiority is claimed. |

The foundation also corrects the coauthor of *Reasoning with Concepts* to **Matías Osta-Vélez**, in
agreement with the existing local chapter guide. Source files and source manifests were not edited.

## What this release does not establish

The source set is fixed, but the complete concept/problem inventories remain unfinished. The
three-book checklist, located problem seeds, and 47 chapter probes cover only part of that work.
The earlier 104 requirements and same-author reviews are not a full denominator or an independent
v1.0 acceptance evaluation. This documentation release adds no coverage, compression, comparative
AI reliability, human-process recovery, or Jev capability results. Existing verdicts retain their
original contracts.

## Preservation and verification

The [verification record](VERIFICATION.json) compares all 472 pre-existing files with a snapshot
taken before this task's edits. Only the 13 listed guidance documents changed. All 111 notebooks,
all experiment plans and results, all grammar/runtime/generator files, source files, data, and
frozen manifests remain byte-identical. No experiment or runtime test was executed.

Checks also verify the identical current and frozen foundation documents, the release hashes,
the 42 literature source hashes, and the chapter experiment's 14 dependency and 13 source hashes.
Local links and section targets in updated/new Markdown documents were checked. Historical link
maintenance and external URL reachability were outside this alignment review.

`meta/operating_model.md` already differed from its original extraction-manifest hash before this
task. Its new scope edits are recorded here; the acquisition manifest remains an untouched historical
record. The prior working tree, including untracked files, was preserved rather than reset.

## Per-document register

Paths below point to the reviewed documents. “Preserved” means byte-identical to the start of this
task; any old global authority or scope claim is limited as described above and in the foundation.

| Document | Role | Disposition and alignment |
|---|---|---|
| [CONCEPT-MODEL.md](../../../CONCEPT-MODEL.md) | historical design or review | Preserved: Retain the proposal/review for its named candidate. “Current” and implementation-status claims refer to that review, not the project foundation. |
| [DESIGN.md](../../../DESIGN.md) | active guidance | Updated: Pinned v1.0; generalized source-account principles and isolated survey-specific person, fitting, and input-format assumptions. |
| [FOUNDATION.md](../../../FOUNDATION.md) | active guidance | Updated: Versioned the adopted contract, established document precedence and immutable release rules, and corrected Matías Osta-Vélez’s name. |
| [PERSPECTIVES-REVIEW.md](../../../PERSPECTIVES-REVIEW.md) | active guidance | Updated: Pinned the direction review to v1.0; retained the open architecture and distinct evidence claims. |
| [R01-concrete-program-abstraction-discovery-20260916.md](../../../R01-concrete-program-abstraction-discovery-20260916.md) | frozen experiment contract | Preserved: R01 retains its original survey objective, grammar, gates, and authorization history; it is not v1.0 acceptance. |
| [README.md](../../../README.md) | active guidance | Updated: Linked the adopted version and review; limited factory infrastructure to adopting rounds. |
| [RESEARCH-STRATEGY.md](../../../RESEARCH-STRATEGY.md) | historical proposal with active scope notice | Updated: Added a scope wrapper around the unchanged historical proposal; its next experiment and architecture are not current commitments. |
| [corpus/R01/round-01/STATUS.md](../../../corpus/R01/round-01/STATUS.md) | corpus or experiment documentation | Preserved: Retain acquisition, sample, migration, or run status. Survey/population objectives apply to the documented application, not the whole project. |
| [corpus/decision-v0.2/README.md](../../../corpus/decision-v0.2/README.md) | corpus or experiment documentation | Preserved: Retain acquisition, sample, migration, or run status. Survey/population objectives apply to the documented application, not the whole project. |
| [corpus/psych-101/README.md](../../../corpus/psych-101/README.md) | corpus or experiment documentation | Preserved: Retain acquisition, sample, migration, or run status. Survey/population objectives apply to the documented application, not the whole project. |
| [corpus/psych-101/raw/train/README.md](../../../corpus/psych-101/raw/train/README.md) | publisher dataset documentation | Preserved: External dataset description is retained as acquired; it does not define project acceptance or reveal an unobserved human process. |
| [design/concepts-v0.1/EXAMPLES.md](../../../design/concepts-v0.1/EXAMPLES.md) | historical design or review | Preserved: Retain the proposal/review for its named candidate. “Current” and implementation-status claims refer to that review, not the project foundation. |
| [design/concepts-v0.1/OBJECT-REVIEWS.md](../../../design/concepts-v0.1/OBJECT-REVIEWS.md) | historical design or review | Preserved: Retain the proposal/review for its named candidate. “Current” and implementation-status claims refer to that review, not the project foundation. |
| [design/concepts-v0.2/BOOK-REVIEW.md](../../../design/concepts-v0.2/BOOK-REVIEW.md) | historical design or review | Preserved: Retain the proposal/review for its named candidate. “Current” and implementation-status claims refer to that review, not the project foundation. |
| [design/concepts-v0.2/IMPLEMENTATION.md](../../../design/concepts-v0.2/IMPLEMENTATION.md) | historical design or review | Preserved: Retain the proposal/review for its named candidate. “Current” and implementation-status claims refer to that review, not the project foundation. |
| [design/concepts-v0.2/NOTEBOOK-REVIEWS.md](../../../design/concepts-v0.2/NOTEBOOK-REVIEWS.md) | historical design or review | Preserved: Retain the proposal/review for its named candidate. “Current” and implementation-status claims refer to that review, not the project foundation. |
| [design/concepts-v0.2/OBJECT-REVIEWS.md](../../../design/concepts-v0.2/OBJECT-REVIEWS.md) | historical design or review | Preserved: Retain the proposal/review for its named candidate. “Current” and implementation-status claims refer to that review, not the project foundation. |
| [design/concepts-v0.2/PROPOSAL.md](../../../design/concepts-v0.2/PROPOSAL.md) | historical design or review | Preserved: Retain the proposal/review for its named candidate. “Current” and implementation-status claims refer to that review, not the project foundation. |
| [design/decision-v0.2/REVIEW.md](../../../design/decision-v0.2/REVIEW.md) | historical design or review | Preserved: Retain the proposal/review for its named candidate. “Current” and implementation-status claims refer to that review, not the project foundation. |
| [framework/orchestrator/LOOP.md](../../../framework/orchestrator/LOOP.md) | imported infrastructure contract | Preserved: Applies to rounds that explicitly adopt the factory mechanisms. Factory-local authority and ledger rules do not override Foundation v1.0. |
| [framework/orchestrator/ROUND.md](../../../framework/orchestrator/ROUND.md) | imported infrastructure contract | Preserved: Applies to rounds that explicitly adopt the factory mechanisms. Factory-local authority and ledger rules do not override Foundation v1.0. |
| [framework/schemas/README.md](../../../framework/schemas/README.md) | imported infrastructure contract | Preserved: Applies to rounds that explicitly adopt the factory mechanisms. Factory-local authority and ledger rules do not override Foundation v1.0. |
| [framework/skills/README.md](../../../framework/skills/README.md) | imported infrastructure contract | Preserved: Applies to rounds that explicitly adopt the factory mechanisms. Factory-local authority and ledger rules do not override Foundation v1.0. |
| [framework/skills/decompose/SKILL.md](../../../framework/skills/decompose/SKILL.md) | imported infrastructure contract | Preserved: Applies to rounds that explicitly adopt the factory mechanisms. Factory-local authority and ledger rules do not override Foundation v1.0. |
| [framework/skills/design_null/SKILL.md](../../../framework/skills/design_null/SKILL.md) | imported infrastructure contract | Preserved: Applies to rounds that explicitly adopt the factory mechanisms. Factory-local authority and ledger rules do not override Foundation v1.0. |
| [framework/skills/run_measurement/SKILL.md](../../../framework/skills/run_measurement/SKILL.md) | imported infrastructure contract | Preserved: Applies to rounds that explicitly adopt the factory mechanisms. Factory-local authority and ledger rules do not override Foundation v1.0. |
| [framework/skills/synthesize/SKILL.md](../../../framework/skills/synthesize/SKILL.md) | imported infrastructure contract | Preserved: Applies to rounds that explicitly adopt the factory mechanisms. Factory-local authority and ledger rules do not override Foundation v1.0. |
| [framework/skills/triage_feedback/SKILL.md](../../../framework/skills/triage_feedback/SKILL.md) | imported infrastructure contract | Preserved: Applies to rounds that explicitly adopt the factory mechanisms. Factory-local authority and ledger rules do not override Foundation v1.0. |
| [framework/skills/verify/SKILL.md](../../../framework/skills/verify/SKILL.md) | imported infrastructure contract | Preserved: Applies to rounds that explicitly adopt the factory mechanisms. Factory-local authority and ledger rules do not override Foundation v1.0. |
| [learning/notebooks/decision-dsl/SOLVEIT.md](../../../learning/notebooks/decision-dsl/SOLVEIT.md) | experiment or notebook documentation | Preserved: Describes the associated version, course, probe, or result. Execution evidence remains bounded; it does not establish complete v1.0 coverage or blind back-translation. |
| [learning/notebooks/decision-dsl/concepts-v0.1/README.md](../../../learning/notebooks/decision-dsl/concepts-v0.1/README.md) | experiment or notebook documentation | Preserved: Describes the associated version, course, probe, or result. Execution evidence remains bounded; it does not establish complete v1.0 coverage or blind back-translation. |
| [learning/notebooks/decision-dsl/concepts-v0.2/README.md](../../../learning/notebooks/decision-dsl/concepts-v0.2/README.md) | experiment or notebook documentation | Preserved: Describes the associated version, course, probe, or result. Execution evidence remains bounded; it does not establish complete v1.0 coverage or blind back-translation. |
| [learning/notebooks/decision-dsl/decision-v0.2/README.md](../../../learning/notebooks/decision-dsl/decision-v0.2/README.md) | experiment or notebook documentation | Preserved: Describes the associated version, course, probe, or result. Execution evidence remains bounded; it does not establish complete v1.0 coverage or blind back-translation. |
| [learning/notebooks/decision-dsl/grammar-v0.2/.ipynb_checkpoints/README-checkpoint.md](../../../learning/notebooks/decision-dsl/grammar-v0.2/.ipynb_checkpoints/README-checkpoint.md) | experiment or notebook documentation | Preserved: Describes the associated version, course, probe, or result. Execution evidence remains bounded; it does not establish complete v1.0 coverage or blind back-translation. |
| [learning/notebooks/decision-dsl/grammar-v0.2/README.md](../../../learning/notebooks/decision-dsl/grammar-v0.2/README.md) | experiment or notebook documentation | Preserved: Describes the associated version, course, probe, or result. Execution evidence remains bounded; it does not establish complete v1.0 coverage or blind back-translation. |
| [learning/notebooks/decision-dsl/grammar-v0.2/VALIDATION.md](../../../learning/notebooks/decision-dsl/grammar-v0.2/VALIDATION.md) | experiment or notebook documentation | Preserved: Describes the associated version, course, probe, or result. Execution evidence remains bounded; it does not establish complete v1.0 coverage or blind back-translation. |
| [learning/notebooks/decision-dsl/r01-samples/.ipynb_checkpoints/README-checkpoint.md](../../../learning/notebooks/decision-dsl/r01-samples/.ipynb_checkpoints/README-checkpoint.md) | experiment or notebook documentation | Preserved: Describes the associated version, course, probe, or result. Execution evidence remains bounded; it does not establish complete v1.0 coverage or blind back-translation. |
| [learning/notebooks/decision-dsl/r01-samples/README.md](../../../learning/notebooks/decision-dsl/r01-samples/README.md) | experiment or notebook documentation | Preserved: Describes the associated version, course, probe, or result. Execution evidence remains bounded; it does not establish complete v1.0 coverage or blind back-translation. |
| [learning/notebooks/decision-dsl/theory-coverage/CHAPTER-MATRIX.md](../../../learning/notebooks/decision-dsl/theory-coverage/CHAPTER-MATRIX.md) | experiment or notebook documentation | Preserved: Describes the associated version, course, probe, or result. Execution evidence remains bounded; it does not establish complete v1.0 coverage or blind back-translation. |
| [learning/notebooks/decision-dsl/theory-coverage/FRAMEWORK-TRACE.md](../../../learning/notebooks/decision-dsl/theory-coverage/FRAMEWORK-TRACE.md) | experiment or notebook documentation | Preserved: Describes the associated version, course, probe, or result. Execution evidence remains bounded; it does not establish complete v1.0 coverage or blind back-translation. |
| [learning/notebooks/decision-dsl/theory-coverage/README.md](../../../learning/notebooks/decision-dsl/theory-coverage/README.md) | experiment or notebook documentation | Preserved: Describes the associated version, course, probe, or result. Execution evidence remains bounded; it does not establish complete v1.0 coverage or blind back-translation. |
| [learning/reference/BOOK-PROBLEMS.md](../../../learning/reference/BOOK-PROBLEMS.md) | active guidance | Updated: Pinned v1.0; retained discovery seed IDs and added the source-fidelity and conditional execution obligations for later review. |
| [learning/reference/CHAPTER-COVERAGE-REPORT.md](../../../learning/reference/CHAPTER-COVERAGE-REPORT.md) | recorded experiment result | Preserved: Keep the 47-chapter/104-requirement findings and original wording. Its checklist boundary and “most” target are superseded for current work; no results were regraded. |
| [learning/reference/Concept operations/SOURCE-NOTES.md](../../../learning/reference/Concept%20operations/SOURCE-NOTES.md) | supporting source guide | Preserved: Retain source identity, edition, reading limits, and project interpretations. This is supporting material, not a complete requirement inventory or admission verdict. |
| [learning/reference/DSL-COVERAGE-CHECKLIST.md](../../../learning/reference/DSL-COVERAGE-CHECKLIST.md) | active guidance | Updated: Pinned v1.0 and identified the checklist as an unfinished three-book subset, not the complete acceptance inventory. |
| [learning/reference/Decision Quality/CHAPTER-SUMMARIES.md](../../../learning/reference/Decision%20Quality/CHAPTER-SUMMARIES.md) | supporting source guide | Preserved: Retain source identity, edition, reading limits, and project interpretations. This is supporting material, not a complete requirement inventory or admission verdict. |
| [learning/reference/Decision Quality/FUNDAMENTALS-NOTES.md](../../../learning/reference/Decision%20Quality/FUNDAMENTALS-NOTES.md) | supporting source guide | Preserved: Retain source identity, edition, reading limits, and project interpretations. This is supporting material, not a complete requirement inventory or admission verdict. |
| [learning/reference/FRAMEWORK-OPERATIONS.md](../../../learning/reference/FRAMEWORK-OPERATIONS.md) | active guidance | Updated: Pinned v1.0 and separated draft operation contracts, implementation, and source-case acceptance. |
| [learning/reference/INFORMATION-THEORY.md](../../../learning/reference/INFORMATION-THEORY.md) | active guidance | Updated: Pinned v1.0 and removed external interchange from the current conclusion; no impossibility or superiority claim was added. |
| [learning/reference/LOCAL-LITERATURE.md](../../../learning/reference/LOCAL-LITERATURE.md) | active guidance | Updated: Linked the unchanged source snapshot to v1.0 and distinguished fixed membership from unfinished requirements. |
| [learning/reference/README.md](../../../learning/reference/README.md) | active guidance | Updated: Pinned v1.0 and marked chapter probes/report as preserved evidence that has not passed the new acceptance checks. |
| [learning/reference/RESEARCH-LOG.md](../../../learning/reference/RESEARCH-LOG.md) | historical research log | Preserved: Dated acquisition, reading, and review history remains intact. Earlier access limitations and scope statements are not current policy. |
| [learning/reference/Reasoning with Concepts/CHAPTER-SUMMARIES.md](../../../learning/reference/Reasoning%20with%20Concepts/CHAPTER-SUMMARIES.md) | supporting source guide | Preserved: Retain source identity, edition, reading limits, and project interpretations. This is supporting material, not a complete requirement inventory or admission verdict. |
| [learning/reference/Reasoning with Concepts/REVIEW.md](../../../learning/reference/Reasoning%20with%20Concepts/REVIEW.md) | historical source and candidate review | Preserved: Its “current implementation” explicitly means choice-r10. Retain the source analysis and historical candidate assessment; v1.0 has broader source scope. |
| [learning/reference/THEORETICAL-FOUNDATIONS.md](../../../learning/reference/THEORETICAL-FOUNDATIONS.md) | active guidance | Updated: Pinned v1.0 and identified the synthesis as support for the framework milestone, not a coverage verdict. |
| [learning/reference/Thinking and Deciding/CHAPTER-SUMMARIES-5E-PREVIEW.md](../../../learning/reference/Thinking%20and%20Deciding/CHAPTER-SUMMARIES-5E-PREVIEW.md) | supporting source guide | Preserved: Retain source identity, edition, reading limits, and project interpretations. This is supporting material, not a complete requirement inventory or admission verdict. |
| [learning/reference/Thinking and Deciding/CHAPTER-SUMMARIES.md](../../../learning/reference/Thinking%20and%20Deciding/CHAPTER-SUMMARIES.md) | supporting source guide | Preserved: Retain source identity, edition, reading limits, and project interpretations. This is supporting material, not a complete requirement inventory or admission verdict. |
| [learning/reference/centaur-review/REVIEW.md](../../../learning/reference/centaur-review/REVIEW.md) | bounded paper review | Preserved: Retain the paper-specific evidence and suggested follow-ups; these do not settle the LLM/Jev–DSL architecture or become current acceptance criteria. |
| [learning/reference/centaur-review/research-log.md](../../../learning/reference/centaur-review/research-log.md) | historical research log | Preserved: Dated acquisition, reading, and review history remains intact. Earlier access limitations and scope statements are not current policy. |
| [lib/representation/concepts-v0.1/GRAMMAR.md](../../../lib/representation/concepts-v0.1/GRAMMAR.md) | versioned language contract | Preserved: Authoritative for the named grammar/library version only. A specified or executable construct is not evidence of all literature requirements being met. |
| [lib/representation/concepts-v0.2/GRAMMAR.md](../../../lib/representation/concepts-v0.2/GRAMMAR.md) | versioned language contract | Preserved: Authoritative for the named grammar/library version only. A specified or executable construct is not evidence of all literature requirements being met. |
| [lib/representation/decision-choice-r10-candidate/GRAMMAR.md](../../../lib/representation/decision-choice-r10-candidate/GRAMMAR.md) | versioned language contract | Preserved: Authoritative for the named grammar/library version only. A specified or executable construct is not evidence of all literature requirements being met. |
| [lib/representation/decision-v0.2/.ipynb_checkpoints/GRAMMAR-checkpoint.md](../../../lib/representation/decision-v0.2/.ipynb_checkpoints/GRAMMAR-checkpoint.md) | versioned language contract | Preserved: Authoritative for the named grammar/library version only. A specified or executable construct is not evidence of all literature requirements being met. |
| [lib/representation/decision-v0.2/CONTENT.md](../../../lib/representation/decision-v0.2/CONTENT.md) | versioned language contract | Preserved: Authoritative for the named grammar/library version only. A specified or executable construct is not evidence of all literature requirements being met. |
| [lib/representation/decision-v0.2/GRAMMAR.md](../../../lib/representation/decision-v0.2/GRAMMAR.md) | versioned language contract | Preserved: Authoritative for the named grammar/library version only. A specified or executable construct is not evidence of all literature requirements being met. |
| [meta/operating_model.md](../../../meta/operating_model.md) | scoped infrastructure guidance | Updated: Removed repository-wide authority; scoped factory mechanisms to adopting lines and recognized notebook evidence according to method and provenance. |
| [meta/verdict_layer.md](../../../meta/verdict_layer.md) | imported infrastructure contract | Preserved: Applies to rounds that explicitly adopt the factory mechanisms. Factory-local authority and ledger rules do not override Foundation v1.0. |
