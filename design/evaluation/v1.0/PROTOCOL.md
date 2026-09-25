# Evaluation protocol v1.0

Adopted for subsequent evaluation preparation on September 24, 2026. Foundation `1.0`, source
scope `local-literature-v1`, candidate inventory `0.6`, implemented language `decision-v0.2`.
The inventory is not an admitted acceptance denominator. Language and library hashes must also
be frozen separately for each run. This protocol operationalizes existing foundation commitments;
it does not revise the immutable foundation or regrade old experiments.

## 1. Prepare the requirement before translating it

Each case has a preparation card with source locations, a neutral question or null, the intended
operation, source-grounded meaning items, separate execution obligations, admissible readings,
unresolved issues and contrast probes. Each meaning item has an ID and records its evidence,
attribution, essentiality and origin. Origins are `source_stated`, `reviewer_derived` or
`authored_control`. A derivation must list any extra assumptions; it is not a printed book answer.

The inventory's finding-like title and `question` are review metadata, never automatically copied
into a solving or back-translation prompt. Where the source asks no question, use null. A useful
reviewer question is allowed only with `question_origin: reviewer_task`; it must not masquerade as
the source's question. The preparation register quarantines unreviewed fields rather than guessing
neutral questions for hundreds of records.

Audit numeric givens, but do not infer a computation just because prose contains an age, year,
sample size or chapter number. For every genuinely numerical obligation specify the target quantity,
units, formula or procedure, intermediate checks, assumptions, rounding/tolerance and provenance.
Missing inputs stay missing. Where two interpretations yield different numbers, record both or
block literal replay. A correct final option with incorrect required intermediate values fails.

Source accounts can contain several stages and tasks. Split their obligations without splitting
their identity or dropping inconvenient parts. For example, DQ-P01 has no final house choice in
chapter 4 but supplies a later choice in chapter 5. A chapter-4 fragment cannot pass as the complete
multichapter record. Keep the full-record result separate from a declared fragment result.

### Four obligation modes

These modes describe what a particular obligation requires, not its success:

| Mode | When applicable | Required evidence |
|---|---|---|
| `replay_source` | The source supplies reasoning and its conclusion | A represented derivation, matching output and relevant intermediate/dependency checks |
| `derive_result` | An exercise requests a solution not printed, or a reviewer defines an additional benchmark | Independently justified target, assumptions and derivation; reviewer benchmarks are auxiliary unless admitted to the task |
| `represent_only` | Observations, definitions, reported responses, or proposed mechanisms lack a supplied executable derivation | Item-level semantic preservation; returning a stored fact is retrieval, not recovered reasoning |
| `retain_open` | Missing evidence, incompatible readings, a source contradiction, or an explicitly open conclusion prevents a unique result | Preserve alternatives, missing dependencies and the specific limit; perform any supported suboperations |

The 125 legacy strings are retained in the audit for provenance. There is no automatic semantic
mapping from `required_for_supplied_reasoning` to `replay_source`: RWC-P34 illustrates why that
default can be wrong. Pending mode is null **with an explicit preparation status**, not a fifth
execution mode. Detailed reasons belong in notes. One record can have all four modes.

An explicitly unresolved decision can be fully and faithfully represented. That is different from
an evaluator being unable to establish fidelity. Do not use `retain_open` to excuse a missing DSL
operation when the source supplies a determinate derivation.

## 2. Freeze scope, exposure and implementation

Record the foundation, source snapshot, inventory, protocol, preparation-card, grammar, library,
runtime, model and prompt versions or hashes. Freeze cards, expected results, perturbations and
scoring before authoring the evaluated programs. Any change starts a new revision and preserves
the earlier result; do not repair an oracle after seeing a candidate's answer without recording it.

All 648 current records and the 47 chapter drafts are development evidence. They have already
informed extraction and design. Reserve the other registered units prospectively, but do not call
them unseen merely because their inventory status says `not_started`: chapter guides, prior reviews,
duplicate files, companion material and later-edition excerpts can expose their content.

[SPLIT.json](SPLIT.json) records prospective restrictions and exposure uncertainty. Quarantine
exact duplicates and group translations, edition variants, repeated problems and close templates
before assignment. An entire related-case cluster has one role. Assigning an excerpt to test while
its worked example is in development is leakage. A reviewer must establish exposure status before
releasing a locked challenge. After release or feedback it is spent for that development cycle.
Unknown model pretraining exposure is recorded separately and cannot be certified away.

The 29 units stay in the local coverage boundary even if reserved. Coverage and generalization
are separate reports. Reservation is not a claim that a clean held-out set currently exists.

Freeze the existing language while translating. Record gaps rather than adding private operators,
case-specific callbacks or an answer-bearing name. Python reference arithmetic is an oracle, not
evidence that the DSL represents or computes the same operation.

## 3. Separate information channels

| Channel | Contents | Excluded |
|---|---|---|
| Source curation | Source passages and all source statements, including reported outcomes | Nothing needed to assess source fidelity |
| Derivation input | Neutral task, source premises, admissible rules, declared assumptions | Gold conclusion, expected intermediate values, finding-like title, judge notes |
| Descriptive evidence | Attributed observed responses/conclusions needed to represent an account | Permission to treat a reported label as a derived result |
| Back-translation input | Frozen representation and declared definitions only | Source, preparation card, gold answer, inventory title, source-specific hints, prior outputs |
| Judge packet | Source/card, representation, actual reader output, trace and controls | Authority to fill a missing representation from source knowledge |

Programs may represent a reported conclusion as an attributed fact, because the foundation requires
preserving it. That storage must be separate from the resolving logic. Trace dependencies and
perturbations must show that a computed result does not merely retrieve that fact. Do not give a
solver the descriptive answer channel when the declared task is to derive that answer.

Run back-translation in a fresh context with no repository/source retrieval. Record the exact
delivered payload, model, settings, outputs and access conditions. The author cannot claim to be
a source-blind reader after reading the source. If that context is unavailable, mark the step
`not_run`; neither an authored paraphrase nor a hash substitutes for it.

## 4. Grade meaning item by item

For every item, the judge records one of `preserved`, `changed`, `missing`, `invented` or
`unreviewed`, citing the exact representation expression and reader-output span. Unsupported reader
additions receive their own rows. Separate representation loss from reader error: an absent fact
correctly reported absent still means the source representation lost that fact.

Record independently whether the representation preserves concepts, relations, operation contracts,
attribution, modality, scope/time, unknowns and conclusions. Do not reduce a vague-decision case to
whether its final action matches. Meaning-changing errors in an essential item fail fidelity.

For the ten-case pilot, a second reviewer marks every essential item independently, without seeing
the first scores. Report exact item agreement, disagreement counts and the adjudication for each
disputed item; never overwrite the original marks. An author-review alone is useful development
evidence but cannot qualify for independently reviewed acceptance. For later suites, freeze a
stratified random double-reviewed sample of at least 20% (minimum ten cases), plus all proposed
full cases with source disputes; report unsampled review limits. Final admission still needs an
independent review of each admitted case, not merely agreement on a sample.

## 5. Probe reasoning and names

Pre-register a small set of meaningful changes and their warranted outcomes for each obligation:

- Remove a **necessary** premise: the corresponding intermediate conclusion must lose support,
  expose its missing dependency, or retain a documented alternative derivation. The final option
  need not change if it is robust. Removing irrelevant information is an invariance control.
- Change a relevant premise enough to cross a justified boundary; test the new output and trace.
  Merely nudging a value while the correct action stays the same does not detect a constant answer.
- Include an answer-copying control and a wrong-intermediate-value control. Reject these even if
  their final option matches. Inspect the execution path; a fabricated explanation does not count.
- Change a familiar example's substantive premise. For a modified Linda task, replacing conjunction
  by disjunction changes the inclusion direction; do not let recognition of the story override it.
- Rename nonsemantic identifiers consistently and replace descriptive display labels with tokens.
  Keep operator definitions, types, role relationships, units and legitimate semantic definitions
  available. A fully deleted concept definition is information loss, not merely anonymization.
  Compare reconstruction of structure modulo the renaming map, not recovery of removed English names.
- Include an unknown-input or conflicting-source case and an irrelevant-detail/paraphrase control.
  Always returning `unknown` fails determinate controls; always choosing the familiar answer fails
  changed-premise controls.

Each probe specifies the affected meaning item, changed inputs, expected relation/output, and why
it is warranted. Synthetic changes are labelled controls and are not new literature evidence.

## 6. Verdicts, admission and accounting

Meaning, execution and preparation have different statuses. Use fixed coverage verdicts:

| Verdict | Meaning | Counts as an acceptance pass? |
|---|---|---|
| `full` | All essential items and all applicable obligations pass for the declared scope, with required review | Yes, only within that admitted scope |
| `partial` | Some supported meanings/operations survive; an essential requirement is lost or unmet | **No** |
| `missing` | No adequate representation or required capability is demonstrated | No |
| `source_unresolved` | A source issue prevents adjudication of an essential obligation | No; report separately |
| `unreviewed` | Required preparation, reader evidence or review is absent | No |

An execution subcheck can be `passed`, `failed`, `not_run` or `not_applicable`. Only a reviewed
obligation justifies `not_applicable`; it cannot erase a supplied computation. An unresolved source
decision may receive `full` for faithfully representing its limit, while a disputed source whose
required meaning cannot yet be established remains `source_unresolved`.

Use separate cause tags: extraction, translation, language, implementation, source ambiguity,
source inconsistency, unavailable evidence, reader, or evaluator. Several causes can coexist.
Record adjudications and exclusions with reasons before denominator changes. A source issue does
not become a language defect, and a language defect does not justify shrinking the source scope.

Report per source and concept family, plus unique-case totals and cluster totals. Shared records
may appear under multiple sources, so source subtotals are not additive. Show every status count,
admitted versus candidate denominators, and all exclusions/unreviewed entries. Do not award fractional
credit to `partial`, hide `source_unresolved`, or let numerous easy cases compensate for missing
central distinctions. Concept requirements also need itemized contracts, contrasts and linked
evidence; problem preparation alone does not admit all 343 concept candidates.

## 7. Run the pilot and baseline comparison before scaling

Prepare ten diverse development cases first; [PILOT-CARDS.json](PILOT-CARDS.json) is the initial
candidate set. It includes open choices, observations, qualitative mechanisms, conditional arithmetic
and disputed sources. Do not present one mathematical example as a completed ten-case pilot.

The actual run follows the foundation's seven steps in order: frozen requirements; frozen language;
source-blind reconstruction; distinctions and controls; execution; verdict/cause; source/family
report. Save a status and artifact for each step. Run the ten-case protocol before undertaking
mass conversion of the 648 records. Missing readers or review is an incomplete pilot, not success.

The initial 20-case comparison is specified in [COMPARISON.json](COMPARISON.json). Compare faithful
concise prose, ordinary typed JSON with the **same semantic definitions**, and the DSL. Match
evidence, task, authoring effort and model budget. Unsupported DSL meaning remains a loss, not a
reason to remove the case. Record authoring cost separately from reading/inference cost. Use fresh
sessions and counterbalanced condition order; freeze exact model, prompts, limits and sampling
settings before running. Do not tune and score on the same run.

Measure essential-item errors, unsupported additions, explicit missing-information handling,
applicable execution results, trace/dependency correctness and cost. Report UTF-8 bytes for cases,
case-specific definitions and shared libraries separately; add tokens only with a pinned tokenizer.
Show gross and amortized definition cost at declared reuse counts. Compare size only among accounts
whose required meaning is preserved. Typed JSON is a serious alternative: an equal or better result
does not count as evidence for special DSL syntax.

This small development comparison is diagnostic. It cannot establish a population reliability gain
or generalization threshold. Freeze any later confirmatory effect size, uncertainty method, sample
size and pass criterion before its data are viewed. No comparative gain is claimed by this release.
