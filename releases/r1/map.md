# Problem map

Discover executable concepts and reasoning rules efficiently and reliably from real decision evidence across domains, separating observation/concept adequacy from rule/program plausibility through two closed loops with independent gates, frozen handoffs, and scoped theory reuse.

## Boundary

### Given

- Frozen source corpora in `corpus/` (`decision-v0.2` survey profiles and controls, `psych-101` behavioral experiments, `R01` round-01 cases) and development dialogues under `learning/notebooks/decision-dsl/functional-v0.6/data/`.
- Theoretical literature library in `learning/reference/` (`local-literature-v1`: *Decision Quality*, *Thinking and Deciding*, *Reasoning with Concepts*, plus AI-Newton and Centaur reviews).
- Governing `functional-v0.6` two-loop design (`design/functional-v0.6/DESIGN.md`, `STAGES.md`), Foundation v2.4 (`FOUNDATION.md`), and the 82 passing behavioral tests in `.claude/skills/`.
- Executable Racket runtimes in `lib/representation/` (`functional-v0.6/`, `decision-v0.2/`, `concepts-v0.2/`, `search-v0.4/`).

### Outside

- Claims of recovering a person's actual hidden mental process from retrospective choice fit alone.
- Uncontrolled mutation of shared libraries or silent rewriting of historical runs, receipts, or frozen notebooks.
- Fabricated observations, invented ungrounded rules, or target-leaking shortcuts during forward execution.
- Ratchet infrastructure itself (`ratchetd`, `worker.py`, Console Worker).

## Problems

### extract-observations

- **Objective:** Extract source-faithful, structured semantic observations from raw decision cases while preserving exact evidence spans, entity/option links, utterance vs. event timing, modality, units, and explicit unknowns.
- **Boundary:** One frozen source case (dialogue, survey profile, or behavioral trial) with choice targets kept separate from premises.
- **Success criteria:** Independent representation review passes `source_fidelity`, `semantic_coverage`, and `uncertainty` without dropping stated constraints or fabricating absent facts.
- **Feedback loop:** Representation or explanation review citing a source span defect routes back to `decision-observation-stage` as a new upstream revision and invalidates downstream concepts, rules, and reviews.
- **State:** in progress (v1.1 skill & immutable handoffs verified; 39-observation case 3771 passed representation review).
- **Depends on:** none.

### discover-concepts

- **Objective:** Synthesize executable typed concept definitions over observations via declared enumeration/synthesis, keeping aliases distinct from compositions and verifying operational meaning independently of names.
- **Boundary:** Frozen observation store, primitive vocabulary, search budget, and optional pinned prior theory concepts.
- **Success criteria:** Typed concept synthesis produces connected, source-faithful executable concepts that pass `concept_meaning` and `semantic_coverage` in independent representation review while honestly reporting unvisited search space.
- **Feedback loop:** Inadequate abstraction or missing distinction from either representation review or explanation review routes back to `decision-concept-stage` and requires a fresh representation gate before rule search resumes.
- **State:** in progress (`synthesis.py` 17/17 tests pass; `constructors.py` kind-projection fix verified on case 3771; search budget/linked-concept coverage remains open).
- **Depends on:** extract-observations.

### discover-rules

- **Objective:** Construct scoped executable rules and search positive proof DAGs and rival reasoning programs over a fixed reviewed representation without reading targets during inference.
- **Boundary:** Reviewed observation store + concept evaluations + declared predicate/rule templates; targets checked only after forward execution.
- **Success criteria:** Independent explanation review passes `intermediate_grounding`, `executable_validity`, `applicability`, `reconstruction`, and `counterexamples` with hashed evidence references and non-trivial rival comparison.
- **Feedback loop:** Rule or composition defect routes back to `decision-rule-stage` (reusing unchanged representation); missing distinction routes back to `discover-concepts`; source-absent reasoning becomes an explicit unresolved disposition.
- **State:** in progress (`search.py` 14/14 tests pass; response-only rule family executed cleanly on case 3771 with 10 grounded response conclusions; decision-capable rule families needed for donation/choice reconstruction).
- **Depends on:** extract-observations, discover-concepts.

### accumulate-theory

- **Objective:** Deduplicate, version, and reuse independently verified concepts and scoped rules across cases so subsequent discovery runs become faster and more reliable without bypassing current-evidence review.
- **Boundary:** Scoped workspace `theory.json` records with dependency hashes, supporting cases, and counterexamples; distinct from shared DSL library releases.
- **Success criteria:** Pinned prior theory entries preserve IDs and scopes, re-evaluate cleanly against new evidence, reduce rediscovery cost on related cases, and record scope failures/counterexamples explicitly.
- **Feedback loop:** Failed applicability or new counterexample on a fresh case narrows scope or rejects transfer without erasing prior case records.
- **State:** in progress (accumulation mechanics verified in `test_cycle.py` / `test_constructors.py` and `two-loop-experiments-01`; natural cross-case accumulation still to be demonstrated).
- **Depends on:** discover-concepts, discover-rules.

### evaluate-generalization

- **Objective:** Measure whether discovered concepts and rules transfer across unseen held-out cases and distinct domains better than declared baselines (constant-choice and random fitting programs) with bounded human intervention.
- **Boundary:** Fresh protected validation/test splits kept strictly outside construction and repair; retrospective reconstruction reported separately from outcome-blind prediction.
- **Success criteria:** Protected-split evaluation reports per-case and overall agreement, baseline margins, theory size including definitions, worker calls/time, cached reuse rate, and zero target leakage.
- **Feedback loop:** Protected-check findings never trigger same-run repairs; they produce manager dispositions that inform the next authorized development cycle with fresh protected checks.
- **State:** not started under Ratchet (harness probes and development diagnostics exist in `two-loop-experiments-01` and `discovery-run-4d`; unseen cross-domain evaluation awaits decision-capable rule families).
- **Depends on:** extract-observations, discover-concepts, discover-rules, accumulate-theory.
