# Review: Grammar v0.4 and the proposed executable-hypothesis design

28 September 2026. Reviewed checkout `89437e9`; review only. The architecture under review is the **28 September DecisionDSL Design Document pasted in the conversation**, sections 1–15. It is not the same document as the existing [27 September process design](DESIGN.md). No proposal is adopted by this review.

**Recommendation: use the new proposal as the direction for the next design version, with the amendments below.** Evidence → Functional Specification → executable candidate is a better contract for inspecting one complete reasoning hypothesis. Grammar v0.4 is a useful implementation starting point, but its search results and traces do not yet meet this contract.

The separation of evidence from interpretation, preservation of contrary evidence, functional obligations, assumption ledger, reconstruction versus prediction, and software checks versus human observations are substantial improvements. One real case before multi-candidate search is a reasonable first milestone. The later pilot and theory coverage need not block that milestone.

**1. High — define what synthesis may introduce.** *Design boundary: overbroad without an admission contract; proposal §§3–5, 11.*

The proposal allows a missing value or rule to be supplied as a documented assumption. That is more permissive than the project's earlier requirement that rules come from an existing library or personal preferences. Documentation makes an invented threshold inspectable; it does not restrict how many thresholds, priorities or conditions the author can invent after seeing the outcome. A constant-answer ban alone cannot prevent an outcome-specific filter assembled from ordinary operators.

This is a design choice to settle explicitly, rather than silently inherit either policy. Recommended contract:

- Freeze the permitted semantic operations, rule/reading versions, applicable parameter domains and case assumptions before synthesizing this candidate.
- Permit new composition to implement the accepted functions. A new psychological rule or meaning is a separate reviewed library proposal, not technical glue.
- Distinguish source-supplied parameters, admitted personal preferences, library defaults and case assumptions. Defaults need case-level disclosure, as the proposal already requires.
- A revised assumption/specification starts a disclosed new attempt. Count attempts across spec revisions as well as within the two-repair budget.

Reconstruction may use the outcome, as proposed. This is an admissibility boundary, not a request to make M1 outcome-blind or to enumerate rival models. The candidate establishes consistency within the accepted assumptions, not evidence for those assumptions.

v0.4 improves this boundary by requiring named readings. However, `(given ...)` arguments still accept arbitrary numeric/name literals, and `(source "...")` checks only for a string. Its current libraries openly identify illustrative entries. Keep that honesty; neither a library entry nor a source string makes a rule evidence-supported. See [grammar lines 61–82](../../lib/representation/search-v0.4/GRAMMAR.md#L61) and [parser lines 388–399](../../lib/representation/search-v0.4/search.rkt#L388).

**2. High — make completeness of the Functional Specification checkable.** *Design contract: undefined at the obligation/schema boundary; proposal §§4, 7, 11.*

The laptop spec is unusually good: retain **all and only** affordable options, then all and only sufficiently warranted options. Its postcondition plus preservation condition excludes vacuous filtering. But `implements F1`, a natural-language claim and a provenance edge cannot establish that the code implements F1. The proposal requires obligations without yet defining their representation, quantification or verification scope.

Before implementation, specify for each required function: applicable input domain, output type, typed pre/postconditions or explicit review obligations, dependency/order constraints, and which checks cover which obligations. Distinguish baseline-case checks, finite boundary fixtures and universal claims. Do not report a universal filter property as proved merely because the baseline and a few fixtures pass. Freeze which functions are required before synthesis; evidence disposition must not allow an inconvenient central claim to become background after a failed fit.

There is a concrete local demand. In PersuasionForGood conversation **4365**, utterance **4374** promises the whole payment for the task. The [current mapping](DISCUSSION.md#L209) records a vocabulary gap because the library's `specific` amount requires a dollar figure; it substitutes enthusiasm. The [library](../../lib/representation/search-v0.4/library/donation-illustrative-v1.dsl#L4) says it predicts the named amount but actually returns only `donate` or `give-nothing`.

I checked the original dialogue, including the preceding clarification of task pay, in the local archive; exact locators and the archive hash are in [SOURCE-CHECK.json](grammar-v0.4-review/SOURCE-CHECK.json). A promise to give the whole task payment is a specified relation, `promised amount = task payment`, even if its dollar value is unavailable. For a binary target, explicitly record the coarser output projection; do not turn the original promise into “unstated amount,” or treat enthusiasm as its complete implementation. This is source/translation/library evidence, not a fresh behavioral evaluation of that participant.

**3. High — separate information available to the model from information available to the actor.** *Design contract: ambiguous temporal ownership; proposal §§2–4, 7.*

The proposal correctly discusses information timing, but the required Evidence fields contain only event time and collection time. Those do not fully express when information was available to the person or what role the program may give it. A retrospective explanation can constrain a reconstructed rule without having been a stimulus at decision time. An analyst's group statistic can help construct a hypothesis without being a statistic the person consulted. A reported belief can also differ from the task's recorded facts.

Add explicit ownership/role and availability fields, allowing unknowns: who held/reported the information, whether it is a task fact, actor report/belief, model context or evaluator target, and availability relative to the relevant action. Enforce these at the function-to-input boundary. Do not require proof of comprehension merely because an option was displayed. The target choice stays in the evaluator even when the author is allowed to see it.

This extends the proposal's existing distinctions; it does not require new cognitive mechanisms or neural data.

**4. Medium — typed attributes and units are necessary but insufficient for concept semantics.** *Design contract: incomplete domain-operation boundary; proposal §6.*

Booleans, numbers, records and units support the laptop example. They do not by themselves define an ordinal survey response, a relative amount such as whole payment, or a vague predicate such as affordable. A numeric response code may support ordering without supporting averaging or ratios. A monetary comparison needs an applicable reference, not just matching units.

Keep generic operations in the kernel, but give domain library definitions contracts for identity/reference, permitted operations, applicable value domain, and treatment of missing inputs. For example, `affordable(option, reference)` should select a versioned operational meaning and identify whose reference it uses. A parameter named `affordable-score` with an undocumented scalar value would conceal the very interpretation the DSL should expose.

The new architecture can support this without adding a large ontology now. Preserve v0.4's separation of named meanings and measures while replacing its untyped field access. Require only the domain contracts needed by the first real case; keep wider conceptual-space coverage a later evidence-driven extension.

**5. High for reuse — v0.4's evaluator has remaining semantic defects and different execution semantics.** *Runtime defects and migration boundary; not a claim that the proposed interpreter already exists.*

All **14 existing conformance tests pass**. Nine additional theoretical-control runs expose distinctions that suite does not cover. They use temporary libraries and the unchanged interpreter. Reproduce with:

```sh
racket design/process-v0.1/grammar-v0.4-review/probes.rkt
```

| Control | Actual v0.4 behavior | Consequence |
|---|---|---|
| `(eligible #t)` read by a conditional | `accept` | Positive control |
| `(eligible #f)` read by the same conditional | Unknown, just as if the field were omitted | Known false is lost |
| `(with (eligible #f) (if eligibile accept decline))` | `accept`; correcting the spelling returns `decline` | An unbound symbol becomes truthy instead of failing scope/type validation |
| Policy `(if #t safe crash)`, with an invalid collection operation in `crash` | Runtime rejection; the same library succeeds when only `safe` is tried | Policy reporting executes an unselected rule |
| An unknown personal rule followed by a fallback | `accept`, with a skipped-unknown note | Documented v0.4 policy, incompatible with the proposal's strict required-unknown blocking unless explicitly modeled |

The false-value defect is in [field lookup](../../lib/representation/search-v0.4/search.rkt#L257): `#f` serves both as the absent-key default and the supplied value. The binding defect follows [atomic validation](../../lib/representation/search-v0.4/search.rkt#L86), [symbol evaluation](../../lib/representation/search-v0.4/search.rkt#L163) and [truthiness](../../lib/representation/search-v0.4/search.rkt#L241). The branch problem follows [policy evaluation](../../lib/representation/search-v0.4/search.rkt#L501), which obtains every tried rule's verdict even after selecting one rule.

The branch control is intentionally ill-typed. Under the new proposal it should be rejected statically, even in an unvisited branch. Under v0.4 it passes static validation and then runs in the unselected branch. These are two separate gaps: typed validation and execution/reporting separation. Ordinary expression-level `if` already evaluates only its selected branch; the finding concerns the **answer policy**, not every conditional.

Preserve both static checking of all branches and runtime evaluation of only the selected path. If alternative diagnostics are wanted, record them as separate evaluations. Also separate `requires a value` from `requires the condition to be true`; current `needs` treats false as not applicable.

Raw traces are strings and looked-up values, without the proposal's stable node/function/event graph. Runtime failure and parse failure are both caught as `rejected`; the proposed `invalid`, `blocked`, `failed`, and typed decision results require a new contract. No operation budget or recursion-cycle guard is present. These capabilities are unimplemented relative to the proposal, rather than defects in claims that v0.4 already provides them. The grammar also already documents rounded trace shares and reversed replay ranges as known issues.

Exact outcomes and complete control expressions are retained in [RESULTS.json](grammar-v0.4-review/RESULTS.json). The editable [review notebook](../../learning/notebooks/decision-dsl/reviews/02_search_v04_execution_contract.ipynb) explains these boundaries. No repairs were applied to v0.4.

**6. Medium — make the change of research contract explicit.** *Design compatibility; proposal §§11–14.*

| Question | Existing process design / v0.4 | New proposal |
|---|---|---|
| What is generated? | Facts plus selections of library rules/readings; a search space | One composed computational realization of an accepted spec |
| What does success mean? | A matching library path; prediction evaluated separately | Every required function implemented, accepted evidence constraints respected, outcome reproduced |
| Can the author see the outcome? | Existing process design requires blindness | M1 explicitly permits reconstruction |
| What does a trace describe? | Evaluations of rules and candidate search | Operations of the candidate program; synthesis search is separate |
| What is the immediate milestone? | Existing dataset/process tests | One real reviewed case package |

The new proposal should supersede the relevant old design clauses in a new version when adopted. It should not silently relabel old `explained` outputs as completed case packages. A single matching rule need not account for the rest of a spec. Likewise, the laptop syntax is a **proposal**, not a v0.4 program.

Keep the illustrative laptop as an interpreter smoke test. It cannot demonstrate the project's handling of vague language, because its thresholds, order and selection criterion are fully supplied. M1's real case should exercise at least one source-to-function interpretation that the simple arithmetic example bypasses, while remaining manually reviewable. Missing evidence should remain an admissible failed result; do not select assumptions merely to force a completed case. A single accepted case establishes feasibility, not reliable extraction, generality, or superiority to a typed ordinary program. The proposed later direct-synthesis comparison is appropriately separate from M1.

**Book citation check.** I read the local copy of *The Neuroscience of Emotion*, printed pp. 16–17, 40–41 and 116–117 (PDF pp. 32–33, 56–57 and 132–133). The page mapping is correct. The first passages distinguish evidence channels and define functions through causal relations; pp. 116–117 explicitly discuss multiple algorithms per function and algorithmic descriptions reaching executable code. The proposal accurately limits this citation to methodological motivation. It does not derive the particular DSL or validate a reconstructed human process. No new web research was necessary.

**Concrete next design deliverable.** Amend the proposal with (1) a synthesis/admission contract, (2) a small typed Functional Specification and obligation schema, and (3) a migration table for unknowns, scope, branching, results and provenance. Apply those on paper to one existing source account before implementation. Keep the frozen grammar and experiments as historical evidence.
