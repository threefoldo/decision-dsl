# Repeatable DecisionDSL discovery stages

The approved workflow implements two closed loops with observation, executable concept building, rule construction, and independent evaluation. Evaluation reviews representation before rules, then reviews explanations after program search. Each stage changes one class of artifact while its inputs remain fixed. Feedback creates a new upstream revision and invalidates dependent results. The stages keep successful abstractions and disagreements available for discovery alongside failures.

| Stage | Agent definition | Reusable skill | Reuse |
|---|---|---|---|
| Observation | [decision-observation](../../.claude/agents/decision-observation.md) | [decision-observation-stage](../../.claude/skills/decision-observation-stage/SKILL.md) | Evidence-matrix provenance and source coverage |
| Concept building | [decision-concept](../../.claude/agents/decision-concept.md) | [decision-concept-stage](../../.claude/skills/decision-concept-stage/SKILL.md) | Optional review of natural-language meanings; executable synthesis is a new workflow |
| Rule construction | [decision-rule](../../.claude/agents/decision-rule.md) | [decision-rule-stage](../../.claude/skills/decision-rule-stage/SKILL.md) | Existing library checklist, scoped to frozen candidate overlays |
| Evaluation | [decision-evaluation](../../.claude/agents/decision-evaluation.md) | [decision-evaluation-stage](../../.claude/skills/decision-evaluation-stage/SKILL.md) | Existing source-to-trace review, with independent evaluation boundaries |

For new work, use the two-loop controller described below: observation → concept → representation review → rule/program search → explanation review. The [cycle-manager skill](../../.claude/skills/decision-discovery-cycle/SKILL.md) dispatches the stage contracts. The agent definitions use this project's existing `.claude/agents/` format; Codex can dispatch the same contracts through its available agent tools and discover the installed skills. Markdown contracts do not themselves start processes or create a background scheduler. Stages run sequentially with versioned file handoffs, not by concurrently editing one shared library.

## Two-loop execution

The governing [design](DESIGN.md) sets semantic adequacy and plausible executable explanations as separate loop gates. `cycle.py` wraps immutable stage handoffs and invokes the same evaluation contract in `representation` and `explanation` phases. It preserves the legacy runner and historical run artifacts.

```bash
python3 .claude/skills/decision-discovery-cycle/scripts/cycle.py init /path/to/new-run --config /path/to/config.json
python3 .claude/skills/decision-discovery-cycle/scripts/cycle.py next /path/to/new-run
# Dispatch the returned request to its configured worker or agent.
python3 .claude/skills/decision-discovery-cycle/scripts/cycle.py complete /path/to/new-run
python3 .claude/skills/decision-discovery-cycle/scripts/cycle.py status /path/to/new-run
```

Worker argv lists, iteration/dispatch/time bounds, gate evidence and optional scoped theory records are specified in the [two-loop protocol](../../.claude/skills/decision-discovery-cycle/references/two-loops.md). `run` needs configured workers; `next`/`complete` also support agent-tool dispatch. A semantic gate cannot be satisfied by a bare `complete` stage status. Representation reviews have proposal evidence only; final explanation review preserves protected-check boundaries.

Repeat `next` → worker → `complete` until terminal. With configured argv workers, `run RUN` drives the same transitions automatically. `run RUN --retry` retries a pending worker failure or invalid output within budget. Worker results carry feedback; `complete` routes it without separate feedback commands.

A rule-only revision reuses observation, concepts, and an unchanged representation review. An observation or concept revision requires another representation gate before rules. Source-absent information or unsupported capabilities stays unresolved; a partial stage requests a bounded new attempt only through explicit retryable/remaining-work fields. Never fabricate a pass to keep the loop running.

For changed external inputs, splits, bounds, or instruction contracts, create a fresh run and record the parent and rationale. Do not mix legacy `start`, `finish`, `feedback`, or `update-input` commands into the two-loop interface. Existing receipts, notebooks, and their archived implementations retain their original contracts; updated live skills intentionally make previous live reuse stale.

## Constructors, theory reuse, and verification

The [typed concept helper](../../.claude/skills/decision-concept-stage/scripts/synthesis.py) enumerates connected Boolean bodies, keeps aliases outside composition budget, preserves unknown evidence, and checks prior-concept dependency hashes. The [typed rule/search helper](../../.claude/skills/decision-rule-stage/scripts/search.py) instantiates declared predicate slots and retains positive proof DAGs and rival scoped conclusions. Targets are checked only after inference. Both are reusable JSON adapters with explicit unsupported-operation reports; they do not change legacy Racket semantics.

[Constructor workers](../../.claude/skills/decision-discovery-cycle/scripts/constructors.py) connect both helpers to frozen stage requests. Configure concept/rule argv as `["python3", "/absolute/path/to/constructors.py", "{request}"]`. Extraction and independent representation/explanation judgments use configured agent workers with fresh review contexts. Label self-review explicitly; it cannot establish independent admission. Module hashes, gate evidence and snapshots are pinned. A receipt validates identity, not the semantic truth of a reviewer judgment.

Pin a prior run's `theory.json` as `concepts` and/or `seeds` to reuse tested-scoped definitions. Constructors preserve IDs and previous scopes, re-evaluate concepts against current evidence, and use prior rules as hypotheses requiring current review. Previous admission does not bypass either gate. Final qualifying review registers workspace theory only; shared-library release remains separate.

The [new executable notebook](../../learning/notebooks/decision-dsl/functional-v0.6/08_two_loop_discovery.ipynb) shows a generated same-occurrence concept, actual rule proofs, a target-matching but unsupported conclusion, its minimal repair, and both gate transitions. It uses clearly labelled authored controls and archived implementation files; no live semantic backend or natural cross-domain discovery result is claimed.

All 80 behavioral checks passed on 2026-10-03: 10 legacy handoffs, 29 two-loop controller checks, 10 actual constructor integrations, 17 synthesis checks and 14 rule/search checks. Fixtures span more than one synthetic domain and cover source repair, representation reuse, unknowns, protected splits, immutable receipts, scoped admission, budgets and interrupted-result recovery. Accumulation checks register actual constructor outputs, reuse them against new evidence, and preserve their previous scopes without bypassing current review. Run the five suites from the repository root:

```bash
python3 .claude/skills/decision-discovery-cycle/scripts/test_stages.py
python3 .claude/skills/decision-discovery-cycle/scripts/test_cycle.py
python3 .claude/skills/decision-discovery-cycle/scripts/test_constructors.py
python3 .claude/skills/decision-concept-stage/scripts/test_synthesis.py
python3 .claude/skills/decision-rule-stage/scripts/test_search.py
```

## Legacy four-stage runner

The [handoff protocol](../../.claude/skills/decision-discovery-cycle/references/protocol.md) specifies input visibility, result envelopes, feedback, splits, and bounded completion. The [handoff tool](../../.claude/skills/decision-discovery-cycle/scripts/stages.py) initializes a run, starts numbered attempts, finishes verified results, reports stale dependencies, and routes feedback. It records source and contract hashes, preserves previous attempts, and refuses out-of-order or incomplete handoffs. It does not execute the agents or judge semantics.

For an explicitly selected legacy replay, supply a configuration declaring actual source paths, observation vocabulary, primitives, rule operators, runtime modules, proposal/validation/test IDs, and search budgets. Use the protocol's example structure. Keep final checks in evaluation-only inputs. Each stage receives a `request.json` with snapshot paths and writes `output/result.json` plus its own artifacts.

```bash
python3 .claude/skills/decision-discovery-cycle/scripts/stages.py init /path/to/run --config /path/to/config.json
python3 .claude/skills/decision-discovery-cycle/scripts/stages.py start /path/to/run observation
# Dispatch decision-observation with the returned request path.
python3 .claude/skills/decision-discovery-cycle/scripts/stages.py finish /path/to/run observation
```

Continue with concept, rule, then evaluation. A completed extraction may contain justified unknowns; an unperformed required task is partial and blocks dependent starts. Runtime errors, unsupported operators, and missing source information must remain visible.

Feedback cites an artifact or source span and names a defect or useful abstraction. An observation correction restarts observation and everything downstream; a concept revision restarts concept, rule, and evaluation; a rule revision restarts rule and evaluation. Evidence absent from the source is routed to the manager as unresolved. Feedback never requires an observation that produces a desired outcome.

A historical replay uses its archived contracts. Changed live stage instructions require a new declared run; do not rewrite historical receipts. The runner detects changed contract content even if the metadata version was not incremented. Shared protocol changes invalidate every stage. External source/vocabulary/operator/runtime updates are pinned with `update-input`; candidate changes use a new attempt. Candidate promotion into accepted libraries remains separate from this workflow.

## Historical runtime boundary

The historical `discover.py` combines several stages and mutates shared libraries. It is not a compliant staged runner. Stage agents may reuse bounded, inspected helpers in isolated workspaces, but must record unsupported capabilities. Concept bodies and rule candidates come from declared executable search; the language model names, interprets, and reviews them without inventing candidate bodies.

When using a declared Racket backend, the v0.6 runtime provides chains and an integer `derivations` diagnostic. A concept-only value/provenance adapter may be needed. Symbolic entities are linked through shared variables; `equal` is numeric. Missing times can be mapped to zero by `at`, so temporal concepts must report unknown time explicitly. Evaluation keeps retrospective reconstruction separate from prediction and reports unavailable independent prediction honestly.

## Legacy handoff validation

Skill validation checks metadata and scaffold integrity. Handoff regression checks exercise snapshot tampering, incomplete dependencies, routed revisions, and contract updates. Small independent forward exercises challenge stage behavior and do not establish discovery performance. A complete research cycle still requires its actual evidence, generated programs, and evaluation artifacts.

```bash
python3 .claude/skills/decision-discovery-cycle/scripts/test_stages.py
```

## Historical first completed run (2026-10-02)

[Staged discovery 01](../../learning/notebooks/decision-dsl/functional-v0.6/data/staged-discovery-01/README.md) completed all four agents twice, with frozen receipts. Independent evaluation routed an approximate-range extraction defect back to observation; observation skill 1.1 and a targeted repair preserved 677 other records and all 47 targets. Fresh downstream execution stayed invariant. The bounded search generated 100 concepts and 60 rule candidates; no rule was admitted and scoped reconstruction remained 9/17. The historical checks had already been development evidence, so this run makes no unseen prediction claim.

The [executable notebook](../../learning/notebooks/decision-dsl/functional-v0.6/07_staged_discovery.ipynb) shows the question/answer join, unknown-time failure, rejected matching rule, and source repair. Seed scope, runtime defaults and vocabulary gaps remain separately pinned next-run work.

