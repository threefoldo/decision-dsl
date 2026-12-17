# DecisionDSL v2 — Universal StoryGraph Architecture

**Status:** Experimental v2 (`DecisionPrinciples.V2`) · **16 December 2026**
**Implementation:** [V2.lean](../../lib/decision-principles/DecisionPrinciples/V2.lean) · [StoryGraph.lean](../../lib/decision-principles/DecisionPrinciples/V2/StoryGraph.lean) · [Native runner](../../lib/decision-principles/DecisionPrinciples/V2/Runner.lean) · [Study runner](../../lib/decision-principles/studies/story-graph-v2/Run.lean) · [20-case experiment](../../lib/decision-principles/studies/story-graph-v2/README.md) · [Translator skill](../../.claude/skills/story-graph-translate/SKILL.md)

## 1. Reconstruct the story

**The choice is part of the story.** A person can make a plan, change their mind, act and later describe the result. Take all of those events as given when the source reports them. Ask how the facts could fit together under one consistent account of the person's decisions and behavior.

**One logically coherent interpretation is enough.** Several accounts may fit the same facts. A successful reconstruction establishes what follows if its premises hold. The person's actual motives may remain unknown.

The goal is to **turn decision-making into programming**. An LLM can often tell a persuasive story, but the prose alone leaves the inference steps hidden and gives us no verified procedure to run again. The reusable result of this work is a library of universal reasoning rules verified in Lean, together with world and domain knowledge that supplies their premises. On a new case we should be able to change the facts, run the library and inspect how it reached an explanation.

### What counts as an interpretation

1. **Record the whole account.** Keep the source, actor and timing of each fact, including reported choices, stated reasons, changes of plan and later outcomes. Distinguish alternatives mentioned in the story from ones added for comparison. Use existing coded inputs when available. Otherwise a frozen LLM translates the source facts only.
2. **Derive reasons for every option.** Apply the same Lean rules to the circumstances and reusable knowledge. Keep reasons on both sides of a tradeoff. An action can tell us what needs explaining, but inferring a preference solely from that action and then citing it as the explanation would be circular.
3. **Connect the events.** Trace each decision and behavior to its premises through named rules. Account for all the facts together, including facts that count against the chosen action. Explain how a later outcome fits without using it as an earlier cause. Identify any fact that remains unconnected.
4. **Expose missing premises.** If a link needs an assumption, state it as a hypothesis and show what the rules derive with and without it. Check that the assumptions can hold together across the story and respect the source. If no coherent chain is available, report the open event and the missing link.

Reconstruction and prediction answer different questions. Reconstruction asks how the observed sequence could make sense. A forward test withholds the decision and later outcomes, freezes the result and then scores it against the choice. Changing the recorded choice may change the reconstruction and the score. It must leave the earlier reasons and forward result unchanged. A tie in that test is compatible with a complete reconstruction.

### The Easter visit

In [HappyDB 78836](../../lib/decision-principles/studies/story-graph-v2/CASES.md#happydb-78836--happydb-family-holiday), visiting family for Easter meant driving six hours each way. The writer initially planned to stay away because of the drive, then changed their mind and went home. They gave no reason for the reversal and later reported no regrets.

| Event | How the rules connect it | Evidence or assumption |
|---|---|---|
| Plan to stay away | Long travel imposes a burden. Staying away avoids it. `u_cost_deters` supplies a reason for the plan and `u_connect_initial_plan` links it to the record. | The writer explicitly cited the drive. |
| Change of mind | The knowledge base treats Easter as a family holiday with an expectation of gathering in person. Driving home meets it. This supplies a possible reason to go. `u_connect_reversal` links that reason to the change. | **Hypothesis** (`salience_shift`). The writer began to focus on being with family. |
| Drive home | `u_competing_forces` keeps the family visit and travel burden in tension. `u_connect_action_precedence` links the visit to the action. | **Hypothesis** (`outweighs`). Gathering in person mattered more than avoiding the drive. |
| No regrets | `u_connect_outcome` finds the later feeling consistent with the reason to visit. | The writer reported this feeling after the trip. It cannot establish the earlier motive. |

**One possible reading.** The long drive put the writer off at first. When the writer thought about spending Easter with family, being there may have mattered more than the hours on the road. The writer went home and later reported no regrets.

Without hypotheses, Lean connects the initial plan and later feeling. Adding only `salience_shift` explains the reversal but leaves the action open. Adding only `outweighs` explains the action but leaves the reversal open. Together they connect all four events. The holiday expectation can transfer to another story in the same cultural context. The assumptions about this writer stay with this interpretation.

Lean's `interpret` proposes these same two hypotheses when given the story without supplied assumptions. To inspect their effect, replay the case from the repository root with the hypotheses switched off and then on.

```sh
(cd lib/decision-principles && lake build story-graph-v2)
python3 lib/decision-principles/studies/story-graph-v2/evaluate.py --case HappyDB-78836
python3 lib/decision-principles/studies/story-graph-v2/evaluate.py --case HappyDB-78836 --bridges
```

## 2. Reusable rules, knowledge and story facts

In a flat option table, mapping `occasion = Easter` directly to `values_in_person = true` would hide the holiday expectation, the way the visit fulfills it and the assumption about the writer's priorities. Different translators might encode that same leap as duty, a preference for meeting in person or a goal of keeping in touch. Making the intermediate steps explicit lets us check the translation and reuse the general reasoning even when the occasion, norms and costs differ.

The design aims to capture recurring structure across cases.

- **Universal rules** express patterns that transfer across domains. Add a rule only when the existing rules cannot express an inference that recurs across domains. Keep names, case IDs and recorded answers out of the rules.
- **World and domain knowledge** supplies reusable facts and defaults. Record where each applies. A fact such as `promotes(case_x_action, case_x_goal)` that encodes a single answer defeats reuse. Keep personal assumptions with the interpretation that needs them.
- **Test reuse** by running the same rules and knowledge on new stories. Track cases per rule, uses per knowledge entry and the share of entries used in at least two cases. Check the resulting explanations for lost distinctions, such as a change of plan that disappears when only the final action is coded.

Three inputs contribute to a story graph. Lean keeps each proposed assumption separate so we can replay the story without it.

~~~text
  ┌─────────────────────────────────────────────────────────────────────┐
  │ 1. Universal reasoning rules (18 in the current library)            │
  │    Compressed laws of practical reasoning in V2/StoryGraph.lean.    │
  │    Shared across cases. No domain nouns or case IDs.                │
  └───────────────────────────────┬─────────────────────────────────────┘
                                  │
  ┌───────────────────────────────▼─────────────────────────────────────┐
  │ 2. World and domain knowledge (world_kb.json — pure data)           │
  │    Reusable common-sense triples: instance_of, norm_of, promotes,   │
  │    harms, imposes_cost. Shared identically across all stories.      │
  └───────────────────────────────┬─────────────────────────────────────┘
                                  │
  ┌───────────────────────────────▼─────────────────────────────────────┐
  │ 3. Extracted Story Facts  (storyFact dots — visible dots only)      │
  │    Atomic text-grounded facts tagged with phase (before / decision  │
  │    / after) and source. Keep hypotheses separate from these facts.  │
  └───────────────────────────────┬─────────────────────────────────────┘
                                  │  deriveUniversal (Lean 4)
                                  ▼
               Derived reasons, rule traces and open events
                                  │
                                  │  interpret can propose hypotheses
                                  │  and rerun the same rules
                                  ▼
              A possible account with its assumptions and gaps
~~~

### 2.1 Temporal Phase Lattice & Cutoff Isolation

Every `Node` carries a `Phase`: `before` (0) < `decision` (1) < `after` (2).
Every `Rule` declares `maxPhase`:
- **Pre-choice causal & common-sense rules (`maxPhase = .before`):** Can read ONLY `.before` nodes. Later outcomes (`no_regrets`, `felt_good`) and the decision itself (`actual_action`, `changed_mind`) are mathematically excluded.
- **Decision-connection rules (`maxPhase = .decision`):** Connect pre-choice derived reasons/tension/substitutes to `actual_action` and `changed_mind`, still blind to `.after`.
- **Retrospective coherence rules (`maxPhase = .after`):** Connect `.after` outcomes to the story graph explicitly as `coherent(later_feeling, ...)`—never as pre-choice causes.

### 2.2 Epistemic Provenance Kinds

Every dot carries an explicit `NodeKind`:
- `storyFact` — a structured fact grounded in the source, including a recorded choice (`depth = 0`).
- `worldKnowledge` — static declarative fact in `world_kb.json` (`depth = 0`).
- `commonSense` — invisible dot materialized by ontology/property inheritance (`depth ≥ 1`).
- `derived` — invisible dot materialized by motivational, structural, or connection reasoning (`depth ≥ 1`).
- `hypothesis` — an explicit assumption, such as `outweighs` or `salience_shift`, tested separately to explain an open event (`depth = 0`). Universal rules cannot emit `.hypothesis` nodes.

Lean's `interpret` first runs the shared rules without assumptions. If a decision needs more explanation, it can propose a priority between competing reasons or a shift in attention. If the story lacks a reason, it can hypothesize an unstated goal and a way the action serves it. Lean reruns the same rules with those assumptions marked as hypothetical. Even a hypothesis about an earlier preference belongs only to that interpretation. Keep it out of the independent forward test.

### 2.3 The 18 Fixed Universal Reasoning Rules ($O(1)$)

All 18 rules live in `DecisionDSL.V2.StoryGraph.universalRules`:

| Group | Rule ID | 1-Hop Universal Principle | Max Phase |
|---|---|---|---:|
| **Ontology & Property Inheritance (4)** | `u_category_norm` | `occasion(?x) ∧ instance_of(?x, ?cat) ∧ norm_of(?cat, ?norm) ⇒ active_norm(?x, ?norm)` | `before` |
| | `u_category_promotes` | `option(?a) ∧ instance_of(?a, ?cat) ∧ promotes(?cat, ?g) ⇒ promotes(?a, ?g)` | `before` |
| | `u_category_harms` | `option(?a) ∧ instance_of(?a, ?cat) ∧ harms(?cat, ?g) ⇒ harms(?a, ?g)` | `before` |
| | `u_property_cost` | `option(?a) ∧ has_property(?a, ?prop) ∧ imposes_cost(?prop, ?cost) ⇒ has_cost(?a, ?cost)` | `before` |
| **Motivational Reasoning (6)** | `u_norm_expects` | `actor(?p) ∧ active_norm(?x, ?norm) ∧ fulfills(?a, ?norm) ⇒ expected_behavior(?p, ?a, ?norm)` | `before` |
| | `u_expectation_motivates` | `expected_behavior(?p, ?a, ?norm) ⇒ pro_reason(?p, ?a, ?norm)` | `before` |
| | `u_goal_promotes` | `option(?a) ∧ has_goal(?p, ?g) ∧ promotes(?a, ?g) ⇒ pro_reason(?p, ?a, ?g)` | `before` |
| | `u_goal_harms` | `option(?a) ∧ has_goal(?p, ?g) ∧ harms(?a, ?g) ⇒ con_reason(?p, ?a, ?g)` | `before` |
| | `u_cost_deters` | `actor(?p) ∧ has_cost(?a, ?cost) ∧ avoids(?b, ?a) ⇒ con_reason(?p, ?a, ?cost) ∧ pro_reason(?p, ?b, ?cost)` | `before` |
| | `u_unmet_prereq` | `requires_before(?p, ?a, ?cond) ∧ unmet(?p, ?cond) ∧ avoids(?b, ?a) ⇒ con_reason(?p, ?a, ?cond) ∧ pro_reason(?p, ?b, ?cond)` | `before` |
| **Structural Combination (2)** | `u_competing_forces` | `pro_reason(?p, ?a, ?r_pro) ∧ con_reason(?p, ?a, ?r_con) ⇒ tension(?p, ?a, ?r_pro, ?r_con)` | `before` |
| | `u_blocked_substitute` | `has_goal(?p, ?g) ∧ option(?orig) ∧ promotes(?orig, ?g) ∧ blocked(?p, ?orig) ∧ option(?sub) ∧ promotes(?sub, ?g) ∧ feasible(?p, ?sub) ⇒ forced_substitute(...)` | `before` |
| **Story Connection (6)** | `u_connect_initial_plan` | `initial_plan(?p, ?b) ∧ pro_reason(?p, ?b, ?r) ⇒ explains(initial_plan, ?b, ?r)` | `before` |
| | `u_connect_substitute` | `forced_substitute(?p, ?sub, ?orig, ?g) ∧ actual_action(?p, ?sub) ⇒ explains(actual_action, ?sub, ?g)` | `decision` |
| | `u_connect_action_precedence` | `tension(?p, ?a, ?r_pro, ?r_con) ∧ actual_action(?p, ?a) ∧ outweighs(?p, ?r_pro, ?r_con) ⇒ explains(actual_action, ?a, ?r_pro)` | `decision` |
| | `u_connect_avoid_precedence` | `tension(?p, ?a, ?r_pro, ?r_con) ∧ avoids(?b, ?a) ∧ actual_action(?p, ?b) ∧ outweighs(?p, ?r_con, ?r_pro) ⇒ explains(actual_action, ?b, ?r_con)` | `decision` |
| | `u_connect_reversal` | `initial_plan(?p, ?b) ∧ changed_mind(?p, ?b, ?a) ∧ pro_reason(?p, ?a, ?r) ∧ salience_shift(?p, ?r) ⇒ explains(changed_mind, ?a, ?r)` | `decision` |
| | `u_connect_outcome` | `actual_action(?p, ?a) ∧ pro_reason(?p, ?a, ?r) ∧ later_feeling(?p, ?feel) ∧ instance_of(?feel, positive_feeling) ⇒ coherent(later_feeling, ?feel, ?r)` | `after` |

The coverage check also counts `actual_action` as connected when `isUnopposedAction` holds. The action has a supporting reason, no recorded opposing reason and retains the benefits in tension on options it avoids. Several options may qualify. This check alone establishes neither strict dominance nor a unique motive.

## 3. Machine-Checked Guarantees & Lean Verification Gate

Lean checks the structure of the universal rules and knowledge base and proves the properties below. The interpretation remains conditional on the source coding, the applicability of the background knowledge and any explicit hypotheses. For example, Lean can check how a holiday norm generates a reason to visit. Whether this particular family observed that norm is a separate question.

Proved in [StoryGraph.lean](../../lib/decision-principles/DecisionPrinciples/V2/StoryGraph.lean) and audited in [Verify.lean](../../lib/decision-principles/studies/story-graph-v2/Verify.lean) with **zero `sorry` and zero custom axioms**:
- **`universalRules_wellFormed`:** Lean's kernel checks that every rule in `universalRules` has a unique ID, valid layer (never `.storyFact`/`.hypothesis`), non-empty premises/conclusions, exact canonical schema arity (`predicateArity`), range-restriction (zero unbound `?` variables in conclusions), phase safety, no self-loops, and zero domain literals.
- **`kbWellFormed` & `kbWellFormed_no_contradiction`:** Lean verifies any declarative `world_kb.json` has unique ground `.worldKnowledge` entries at `depth = 0`, exact schema arity, valid phases, **no `promotes`/`harms` contradiction** on any `(category, goal)`, and **acyclic `instance_of`** taxonomy edges.
- **`derive_preserves_arity` & `derive_preserves_ground`:** Well-formed rules operating on valid ground seeds can **never** emit an arity-malformed atom or an unbound `"?var"` anywhere in the derived graph.
- **`after_excluded_from_before` & `decision_excluded_from_before`:** `.after` and `.decision` dots are invisible to `.before` rules.
- `derive_preserves_seed` and `no_silent_hypothesis` establish that forward chaining preserves the inputs and introduces no hypotheses on its own. `interpret_assumptions_are_hypotheses` ensures that `interpret` explicitly tags every assumption it proposes.
- Each evaluation uses `validateRequest` to check the knowledge base, allowed story and bridge predicates, argument counts, ground terms and timing of recorded actions, reversals and later feelings. The separate `--verify-library` check validates the rule library and knowledge base.

## 4. Empirical Findings (`studies/story-graph-v2`)

For reconstruction, count which events the rules connect, which need assumptions and which remain open. Inspect whether the links make sense together. A coverage count alone cannot establish consistency across the story. Report forward prediction separately.

### 20-Case Curated Story Benchmark (`cases.jsonl`, [CASES.md](../../lib/decision-principles/studies/story-graph-v2/CASES.md))
Across **20 real cases spanning all 6 datasets** and **120 Lean evaluations**:
- **0 / 120 control failures** (silent hypothesis, post-outcome isolation, decision-blindness, adversarial KB injection, story-dot order reversal, plus counterfactual knockout and validator attack tests).
- **11 / 20 cases** connected all target events without hypotheses. Another **8 / 20** connected them with one or two supplied hypotheses. In **1 / 20** (`SHP-R03`), the source gave no reason for refusing a hug and the action remained open in this experiment.

The separate `interpret` run illustrates the difference between a possible explanation and a stated reason. For `SHP-R03`, Lean can hypothesize that declining the hug served a personal goal. That connects the refusal while leaving the actual reason unknown.

### 2,000-Case Cross-Domain Scale Stress Test (`scale2000.py`, [SCALE_2000.md](../../lib/decision-principles/studies/story-graph-v2/SCALE_2000.md))
Across **2,000 real cases spanning 9 domains** (`properties-v1` 406, `reconstruction-100` 100, `interaction/new.psv` 20, `foundations` 1,474 Time/Risk/Explore trials) and **10,000 native Lean evaluations** (`2.91s`, `3,436 evals/sec`) using the **exact same 18 universal rules** (`111.1 cases/rule`) and **22-fact KB** (`90.9 cases/fact`, mean `241.8 cases/used fact`):
- **0 / 2,000 control failures** on silent hypotheses, decision-blindness (drop & flip), and adversarial KB non-interference.
- **Reconstruction (`interpret`).** Lean connected `actual_action` in **1,954 of 1,954** scored decisions, averaging **1.08 assumptions** per decision. Of these, 265 used no assumptions, 1,430 assumed a priority between derived reasons and 259 hypothesized an unstated goal. The [scale script](../../lib/decision-principles/studies/story-graph-v2/scale2000.py) checks the recorded action in the first interpretation. Explaining every event in the full source story is a broader goal.
- **Separate forward test (0 hypotheses, answer-blind).** Before hypothesis synthesis, the rules selected a single unopposed option in 413 of 1,954 scored cases (`229` match / `184` conflict), surfaced competing reasons (`tension`) in `1,425` cases, and left `116` cases silent.

## 5. Open Questions & Required Next Experiments

Before promoting v2 beyond experimental status, four implementation risks require dedicated experiments:
1. **Translator consistency across models/agents:** Run two independent frozen LLMs with [story-graph-translate](../../.claude/skills/story-graph-translate/SKILL.md) on blind unseen narratives and measure exact predicate/entity agreement and downstream graph overlap.
2. **World KB governance & canonical vocabulary:** Compressing `world_kb.json` from 40 single-use facts down to **18 canonical facts** across 20 cases achieved `2.17` mean cases/fact (`11/18` facts reused ≥ 2 cases, `3.05` mean max derivation hops). Next, test whether a bounded canonical ontology (~30–60 facts) saturates on 50–100 fresh unseen cases without per-case concept minting.
3. **Multi-hop taxonomy & defeasible exceptions:** Current inheritance is 1-hop (`instance_of` → `norm_of` / `promotes`). Test multi-hop taxonomy chains (`Easter → Christian_holiday → major_family_holiday`) and explicit exception handling when a story contradicts a world-KB default (combining v2 StoryGraph with v1.LayeredContext's observation-dominates-prior lattice).
4. **Quantitative & multi-actor decisions:** Extend the universal predicate set only if fresh cases demonstrate genuine need for numeric bounds (budgets, deadlines), uncertainty/probabilities, or competing speaker beliefs (actor vs. counterparty).
