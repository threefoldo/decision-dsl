# Layered Context, Defeasible OO Priors, and Verified 3-Stage Evaluation

**Design specification & empirical test · 15 December 2026**

[Context & Process Proposal](README.md) · [Execution Contract](contract.md) · [Lean 4 Core](../../lib/decision-principles/DecisionPrinciples/V1/LayeredContext.lean) · [Anchor Checks](../../lib/decision-principles/studies/layered-context-v1/Check.lean) · [406-Case Study](../../lib/decision-principles/studies/layered-context-v1/README.md)

## How this pilot fits the design

The [library design](README.md#build-both-libraries-in-layers) groups reusable definitions by scope. The core, shared patterns, domain and episode each have a context side and a process side. The four components below describe how a particular evaluator connects facts to a decision trace. A single step, such as screening, can use definitions from every scope.

In the [notebook](notebook.html#giving), the episode supplies a recipient's earlier statement about gifts. A giving rule proposes a trust requirement. A shared resolver identifies its source as an analyst's assumption. A screen uses it only when the policy permits defaults. The recorded refusal enters at comparison time.

## 1. The Architectural Problem

Two tensions limit how far a formal decision library can scale:

1. **Boundary blur between Context and Reasoning:** Mixing observations with policy switches (`@considerPlans`) or pre-judged conclusions (`verifyFirst`, `affordable`) makes it impossible to tell whether a conclusion came from source evidence or from a policy assumption.
2. **Complexity migration during composition:** Composing deep, non-monotonic DAGs with `drop` screens and `unlessPresent` negations (as in the 107-step legacy `comparison.json` profile) turns silence into evidence and leaves composed rules unverified outside the interpreter.

At the same time, real scenarios often have sparse individual data (cold start), where derivation-based object-oriented representations (`Domain`, `Group/Role`, `Role × Domain`, `PersonalHistory`) are valuable — provided inheritance is **never** silently conflated with direct observation or resolved by opaque class-order MRO.

## 2. Four components of the pilot

```text
Layer 1: Observed Context (pure data, flexible entity-claim graph, cutoff ≤ t)
      +
Layer 2: Knowledge Hierarchy (versioned declarative defeasible OO schemas)
      │
      ▼  [Layer 3: Verified Lean Resolution (explicit precedence lattice + provenance)]
Resolved Context (every value tagged with epistemic tier; equal-tier clashes → Conflict)
      │
      ▼  [Layer 4: Shallow 3-Stage Verified Process (screen → evaluate → resolve)]
Decision Trace (surviving options, observed vs. prior votes, actor vs. policy edges)
      │
      ▼  [Separate Frozen Scoring Step]
Comparison against held-out recorded choice
```

### Layer 1: Observed Context (Pure Data)

Three litmus tests keep Context pure:
1. **Two-Policies Test (Invariance):** Anything unchanged when swapping rival policies is Context.
2. **Witness Test (Provenance):** Every claim records `(subject, prop, value, speaker, phase, basis, sourceRef)`.
3. **No Pre-Judgment Test:** Raw claims and option properties (`observed` vs. `assumed`, with `none` for unknowns) stay separate from thresholds, weights, and switches.

### Layer 2: Knowledge Hierarchy (Defeasible OO Priors)

Domain schemas, group/role priors, `(Role × Domain)` interactions, and personal-history defaults are declared as versioned, **positive-premise-only** `DefaultRule` entries (no `unlessPresent` negations). Every schema rule is validated to have tier strictly below `observed`.

### Layer 3: Explicit Resolution in Lean

`resolveProperty` resolves `(subject, prop)` over `activeClaims` (`phase == .earlier`) plus permitted hierarchy rules using the strict precedence lattice:

`observed (5) > personalHistory (4) > roleDomainPrior (3) > groupPrior (2) > domainDefault (1) > unknown`

Four modes support an explicit **Ablation Ladder**: `strict` (observations only), `withDomain`, `withGroup`, and `withPriors`.

### Layer 4: Shallow 3-Stage Process (Zero `drop`, Zero `unlessPresent`)

1. **Stage 1 — Hard Feasibility Screen (`ScreenRule`):** Monotonic exclusion only. A known violation (`some false`) removes an option; any unknown (`none`) on a surviving option suspends with `incomplete`; 0 survivors → `unavailable`; 1 survivor → `required`.
2. **Stage 2 — Independent Reason Evaluators (`ReasonRule`):** Symmetric across all eligible options, with zero cross-rule `drop` or `unlessPresent` overrides. Every vote carries its weakest premise tier (`observed` vs. prior) and provenance list.
3. **Stage 3 — Explicit Resolver (`Policy`):** Combines Stage 2 votes via partial-order priority (`Properties.resolve`), logging `actorEdges` (from `ctx.priorityClaims`) and `policyEdges` (from `pol.policyPriorities`) separately.

## 3. Machine-Checked Lean 4 Guarantees

Implemented in [LayeredContext.lean](../../lib/decision-principles/DecisionPrinciples/V1/LayeredContext.lean) and audited in [Check.lean](../../lib/decision-principles/studies/layered-context-v1/Check.lean) with **zero `sorry` and zero custom axioms** (only standard `propext`, `Classical.choice`, `Quot.sound`):

| Invariant | Lean Theorem |
|---|---|
| Cutoff / phase non-interference | `activeClaims_excludes_non_earlier`, `resolveProperty_cutoff_sound`, `evaluate_cutoff_sound` |
| Strict-mode purity | `strict_priorCandidates_empty`, `strict_ignores_hierarchy` |
| Observation dominance over priors | `observed_dominates_priors` |
| Speaker boundary | `counterparty_not_actor`, `thirdParty_not_actor`, `observedCandidates_ignores_counterparty` |
| No silent MRO tie-breaking | `equal_tier_conflict_preserved` |
| Unknown safety & hard-screen monotonicity | `unknown_blocks_select`, `failed_option_excluded` |

## 4. Worked Walkthrough (`PFG-15830`) & 5 Cross-Domain Anchor Cases

This section uses hand-built inputs. In strict mode the anchor for 15830 has opposing reasons (`conflict`). The separate batch encoding in section 5 has no distinguishing reason (`noReason`) under its strict policy. Both leave giving and keeping open. The distinction matters when deciding which evidence or rule to review.

Verified directly via `#guard` in [Check.lean](../../lib/decision-principles/studies/layered-context-v1/Check.lean):

- **`PFG-15830` (CharitableGiving, cutoff ≤ 15850):**
  - **Strict mode:** `care_for_cause` (`R@15837`) vs. `preserve_review_window` (`R@15849`) → explicit `conflict {G, K}`. Fundraiser's `P@15850` impact claim cannot fire `actor_expects_impact`; turn `15851` disclosure/later claims have zero effect.
  - **Prior-Gate mode:** `PersonalHistory(small_to_trusted)@15845` + `familiar_with_org=false@15847` activates `trust_gate` → `required [K]`.
  - **Prior-Soft mode:** `unverified_org_caution` competes with `care_for_cause` → explicit `conflict {G, K}`.
  - **Cold-Start counterfactual** (drop turns 15837, 15845, 15849; keep only `Parent` + `child_welfare`): Strict returns `noReason {G, K}`; `withGroup` predicts `single [G]` explicitly tagged `roleDomainPrior`.
  - **Multi-role MRO test (`Student` + `Gamer`):** `resolveProperty` on `budget_sensitive` returns `.conflict` with 2 branches (never silent class-order tie-break).
- **`Satp2to` (Relationships):** Actor prerequisite requires `B` (Wait); setting `condition_met = true` releases the restriction to `{A, B}`.
- **`E50` (Purchase):** Clean source encoding of inquiry + unknown condition stays open (`noReason`), never inferring rejection.
- **`Samkcf2` (SharedSpace):** Third-party group rule stays outside actor screening (`single [A]` = build); enabling the explicit named branch `enforceThirdPartyNorm` predicts `required [B]` = wait.
- **`H82998` (Purchase / HappyDB):** Combines observed `low_price` with `Parent × Purchase` prior (`values_item`), tagging each vote with its respective tier.

## 5. Corpus-Wide Application (All 406 Existing Cases)

Applying [apply_cases.py](../../lib/decision-principles/studies/layered-context-v1/apply_cases.py) to all 406 answer-free cases from `studies/properties-v1/programs.jsonl.gz` (6 datasets: PersuasionForGood 247, Scruples 47, Reddit SHP 36, Stack Exchange 33, Amazon 23, HappyDB 20; 360 scored, 46 unscored) via compiled Lean 4 (`Run.lean`):

| Policy | Mode | Single | Contrary | Open | Precision | Obs-Only | Prior-Involved |
|---|---|---:|---:|---:|---:|---:|---:|
| `properties-v1` (`bounded`, 107 steps) | legacy | 162 | 26 | 172 | 86.2% | n/a | n/a |
| `1_strict_observed` | `strict` | 74 | 4 | 282 | **94.9%** | 85 | 0 |
| `2_domain_equal` | `withDomain` | 163 | 43 | 154 | 79.1% | 51 | 162 |
| `3_priors_soft` | `withPriors` | 159 | 48 | 153 | 76.8% | 50 | 167 |
| `4_priors_ordered` | `withPriors` | 177 | 59 | 124 | 75.0% | 50 | 196 |
| `5_priors_plus_third_party` | `withPriors` | 175 | 58 | 127 | 75.1% | 56 | 192 |

### What the Ablation Ladder Shows

- **Strict mode is high-precision and evidentially honest:** 94.9% precision overall (100% on Amazon, HappyDB, PersuasionForGood, Reddit SHP, and Stack Exchange; 85.7% on Scruples), cleanly suspending on `A25` (`incomplete`) when a binding screen has an unknown option flag.
- **Priors are falsifiable per domain, not silently baked in:** Domain event defaults improve `Scruples` (24/28 → 33/35, 94.3%) while keeping four other datasets at 100%. By contrast, treating conversational `actor.approval` in `PersuasionForGood` as a `values_cause` prior drops PFG precision to 66.9% (83/124) — demonstrating the exact acceptance-criterion workflow for keeping weak priors quarantined or explicitly tagged.
- **Zero control failures across 2,030 Lean runs (406 cases × 5 policies):** option reversal (0), key renaming (0), post-cutoff injection (0), strict-mode adversarial hierarchy injection (0), and counterparty speaker injection (0).
