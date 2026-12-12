# functional-v0.6: reliable concept and rule discovery

Updated 2026-10-03 following Norman's two-loop clarification. This is the governing functional-v0.6 discovery design. The earlier implementation and the completed staged-discovery-01 run remain historical evidence; their frozen artifacts are not rewritten.

## Objective

The deliverable is a [Lean library of decision principles](../../lib/decision-principles/README.md) extracted from observed decisions and their reasons. The aim is to cover most principles people use across domains, so a new decision can be explained by composing existing entries. Discovery works backward from recurring reasoning in data to candidate principles. Explanation runs those principles forward on the circumstances of a case and compares the derived choice with the observation.

A solid chain identifies the source of each material premise, distinguishes a reported reason from an assumed one, and shows how each intermediate conclusion follows. Lean checks the formal steps. An independent reading of the case assesses the premise bindings and the plausibility of applying the rule. Several chains may explain a choice. If every available chain needs an unsupported assumption, record the gap.

Assess coverage on fresh decisions from varied domains. Report cases with at least one reviewed chain over all cases attempted, with separate counts for stated and hypothesized reasons, rival explanations, and unresolved cases. Track which principles recur across cases and which still have evidence from only one setting.

The shared machinery consists of typed synthesis, execution, provenance, independent checks, feedback routing, dependency-aware reuse, and theory maintenance. Domain sources, observational vocabulary, scenario facts, and prior theories are explicit versioned inputs. No claim of universal domain coverage follows from a working harness.

## Two closed loops

```mermaid
flowchart LR
    T[Original evidence] --> O[Observations]
    O --> C[Executable concepts]
    C --> V[Representation review]
    V -->|Source defect| O
    V -->|Inadequate abstraction| C
    V -->|Adequate representation| R[Rules]
    R --> S[Search reasoning programs]
    S --> E[Explanation review]
    E -->|Rule or composition defect| R
    E -->|Missing distinction| C
```

**Representation loop:** extract observations, synthesize concepts, execute them, then independently compare the resulting representation with the original evidence. Stop when decision-relevant meaning, entity/option links, qualifications and uncertainty are preserved and remaining gaps are explicit. Full transcription or a concept for every sentence is unnecessary. A bounded stage can finish while a loop remains unresolved.

**Explanation loop:** hold the reviewed representation fixed, construct rules and search executable reasoning programs, then independently evaluate their intermediate claims, applicability and conclusions. A matching conclusion is necessary for reconstructing that conclusion but does not establish plausible reasoning. Several explanations can remain plausible. Outcome prediction is a separate mode requiring target-masked evidence and an outcome-blind selection procedure.

The observation, concept, rule and evaluation agents remain reusable. Evaluation is invoked twice: representation review before rule construction, and explanation review afterward. Each review has a fresh request and frozen dependencies. Changes happen between invocations, never inside a downstream frozen snapshot.

## Evidence and concepts

Observations retain exact evidence, actors, entities, option/commitment or occurrence links, utterance time, separately reported event time, modality, units, ranges and alternate readings. Choice targets stay separate from premises. Unknown dates are not zero; approximate quantities are not exact endpoints; absent personal evidence is not a denial. Runtime limitations remain explicit until a new runtime version is reviewed.

Concept bodies come from executable typed enumeration or synthesis. The LLM extracts, names and critiques meanings and can request a missing distinction; it does not supply executable candidate bodies. Concept evaluations record bindings, values, supporting evidence and unknown/inapplicable dispositions. Each concept's operational meaning is checked independently of its name.

Search indexes aliases separately, reserves its active budget for connected compositions, and records unvisited search space. Supported primitive families and size/depth/time bounds are pinned. Temporal combinations require actual dates and linked roles; a question followed by a response does not establish satisfaction. Previous proposal-case proof structures may be supplied as a frozen next-round input for abstraction. Protected check cases never steer candidate construction.

## Rules and reasoning programs

Rules operate on observations, concept values and intermediate reasoning states. Search keeps case-local hypotheses, dependencies, assumptions, competing programs, counterexamples and unresolved cases. Successful structures and disagreements supply discovery requirements alongside failures. A program's conclusion cannot supply evidence for its own intermediate steps.

Rule families are declared templates, not universal rules. Support, oppose and outweigh remain unseeded; discovery must provide their executable definitions and supporting evidence. Case-local hypotheses may be tested without global admission. Generalization proceeds from a tested local hypothesis to a scoped reusable rule, then to a cross-domain candidate only when transfer evidence exists.

## Independent gates

Representation review checks source fidelity, semantic coverage, executable concept meaning and uncertainty preservation. Explanation review checks source-grounded intermediate claims, executable validity, applicability, plausible reconstruction and counterexamples. Pass/fail/unknown results require hashed evidence references. A receipt proves artifact identity, not semantic truth; evaluator judgments remain explicit and auditable.

The controller admits a loop transition only when all its required checks pass. Feedback identifies the earliest defective stage and its evidence. Missing source information or unsupported operators becomes an unresolved manager disposition. Identical feedback with unchanged relevant inputs stops rather than cycling. Final-test or validation findings cannot trigger same-run construction repairs; adopting them requires a new development scope and fresh protected checks.

## Persistent theory and efficiency

Keep evidence, candidate workspace and tested theory separate. Theory entries record executable definitions, exact dependencies, scope, independent checks, supporting cases and counterexamples. A final review may register a candidate only with demonstrated usefulness, applicability and reuse checks; a matching chain alone cannot register it. Entries remain scoped workspace records and do not silently rewrite accepted DSL libraries.

Exact duplicate definitions are deduplicated. Logical equivalence requires proof; equality on a finite sample is recorded as limited empirical evidence. Compression includes expanded definitions. Retain competing theories when coverage, complexity and contradictions trade off.

Content-based dependency records allow unchanged stages, evaluations and computations to be reused. Changed source meanings invalidate the affected representation and its dependent explanation. Contract changes invalidate their consumers. Reusing identical artifacts is reported separately from fresh execution. Learn reusable tool/skill improvements from demonstrated failures, pin their revisions, and replay affected checks.

## Automated controller and boundaries

The new two-loop controller wraps the existing immutable handoff runner. Its operations are `init`, `next`, `complete`, `status` and `run`. It dispatches configured argv workers without a shell, supplying only a frozen request path. A representation review cannot read protected checks. `run` continues through feedback and retries within declared per-stage iteration, dispatch and worker-time budgets; it persists requests, reviews, terminal dispositions, execution costs and theory records. It can resume an interrupted request without discarding prior outputs.

Workers are explicit executables or agent backends. The repository does not assume API credentials or silently install a model client. Worker-provided semantic judgments are not replaced by string matching. Human involvement is reserved for unresolved semantic choices, missing authority or deliberate scope changes. Bounded exhaustion and unavailable evidence are valid terminal outcomes, not fabricated passes.

The existing `stages.py` interface remains usable for historical four-stage runs. New two-loop runs use `cycle.py`; existing run directories must not be migrated in place.

## Measures and next experiment

Measure useful admitted concepts/rules, source and inference defects, unique-case reconstruction, competing conclusions, scope failures, declared transfer, theory size including definitions, worker calls/time, cached reuse and recorded human interventions. Keep denominators and unsupported checks explicit. Historical v0.6 development sets are diagnostics, not unseen prediction evidence.

The first implementation check runs the controller and typed synthesis on executable fixtures in more than one domain, including source repairs, unknown evidence, rejected inferences, dependency reuse and bounded stopping. These are harness checks, not empirical discovery of human reasoning. A later research cycle should test scoped commitments and revisions with fresh independently reviewed sources and compare discovery efficiency with the prior bounded generator.

[Stage operations and contracts](STAGES.md) describe the implementation. Supporting references include [AI-Newton](../../learning/reference/ai-newton-review/ARCHITECTURE-REVIEW-20261002.md), [AutoMath](https://the-omega-institute.github.io/automath/) and [BootLoops](https://bootloops.ai/). Their research methods inform this design; mathematical verification does not establish a person's hidden reasoning process.
