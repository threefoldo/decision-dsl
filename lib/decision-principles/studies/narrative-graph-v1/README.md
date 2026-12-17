# Universal O(1) NarrativeGraph Study (`narrative-graph-v1`)

[Lean 4 engine & 18 universal rules](../../DecisionPrinciples/V1/NarrativeGraph.lean) · [8-case study & shared KB](Cases.lean) · [Archived notebook](../../../../nbs/1216-story-graph-cases.rnb.json) · [Archived single-case tutorial](../../../../nbs/1216-story-graph-family-visit.rnb.json)

This study separates **compressed universal reasoning rules** from **declarative world knowledge** and **extracted story facts**:

1. **Universal Reasoning Rules (`DecisionDSL.NarrativeGraph.universalRules`)** — **18 fixed, domain-free rules ($O(1)$)**. Zero domain words (`Easter`, `soda`, `charity`, `party`, `commute`, `video`, `sick`, `walk`, `delivery`) appear in any rule, and **zero rules are added** as new cases and domains enter.
2. **Declarative World Knowledge (`sharedWorldKB`)** — pure `.worldKnowledge` data triples (`instance_of`, `norm_of`, `promotes`, `harms`, `imposes_cost`) passed identically to every case. Grounded story predicates (`occasion`, `option`) prevent unrelated KB entries from firing on unrelated stories.
3. **Extracted Story Facts (`storyFact`)** — atomic visible dots from each narrative tagged with temporal phase (`before`, `decision`, `after`) and `source`.

## Eight Real Cases Across Six Domains (Exact Same 18 Universal Rules)

| # | Case | Domain | Visible | Materialized (0-hyp) | Connected (0-hyp) | Open Gaps (0-hyp) | Bridges | Pattern |
|---:|---|---|---:|---:|---|---|---:|---|
| 1 | **HappyDB-78836** | Family Holiday | 11 | 9 | `initial_plan`, `later_feeling` | `changed_mind`, `actual_action` | 2 | Reversal under tension (Easter tradition vs. 12h drive) |
| 2 | **HappyDB-75932** | Health & Habit | 11 | 13 | `initial_plan`, `later_feeling` | `actual_action` | 1 | Tension (health goal vs. soda habit inertia) |
| 3 | **HappyDB-114065** | Work & Logistics | 8 | 6 | `actual_action` | *(none)* | **0** | Unopposed aligned reasons (delivery + avoid commute) |
| 4 | **HappyDB-110046** | Relationship | 10 | 9 | `actual_action`, `later_feeling` | *(none)* | **0** | Blocked substitute (in-person blocked → video chat) |
| 5 | **PFG-15830** | Charitable Giving | 9 | 6 | *(none)* | `actual_action` | 1 | Tension (child-welfare care vs. unmet vetting prerequisite) |
| 6 | **Scruples-Sad7s15** | Family & Rest | 10 | 8 | `initial_plan` | `actual_action` | 1 | Tension (exhaustion burden vs. host reciprocity norm) |
| 7 | **HappyDB-78466** *(+0 rules)* | Health & Work | 9 | 9 | `actual_action` | *(none)* | **0** | Unopposed aligned reasons (recover from illness + avoid strain) |
| 8 | **HappyDB-80675** *(+0 rules)* | Commute & Wellness | 9 | 8 | `later_feeling` | `actual_action` | 1 | Tension (mental refreshment vs. 2-mile walk effort) |

## Universal Rule Compression & Cross-Domain Reuse

All 18 rules in `DecisionDSL.NarrativeGraph.universalRules` fire on real cases, and **14 of 18 fire across 2–6 different domains**:

| Universal Rule Group | Rules | Reuse Across 8 Cases |
|---|---|---|
| **Ontology & Property Inheritance (4)** | `u_category_promotes`, `u_property_cost`, `u_category_norm`, `u_category_harms` | 6/8, 6/8, 2/8, 2/8 |
| **Motivational Reasoning (6)** | `u_goal_promotes`, `u_cost_deters`, `u_norm_expects`, `u_expectation_motivates`, `u_goal_harms`, `u_unmet_prereq` | 6/8, 6/8, 2/8, 2/8, 2/8, 1/8 |
| **Structural Combination (2)** | `u_competing_forces`, `u_blocked_substitute` | 5/8, 1/8 |
| **Phase-Gated Story Connection (6)** | `u_connect_outcome`, `u_connect_initial_plan`, `u_connect_action_precedence`, `u_connect_avoid_precedence`, `u_connect_substitute`, `u_connect_reversal` | 4/8, 3/8, 3/8, 2/8, 1/8, 1/8 |

## Verified Formal Controls

Every `#guard` check in [Cases.lean](Cases.lean) passes:
1. `universalRules.length == 18` ($O(1)$ constant rule count).
2. Zero domain nouns inside `universalRules`.
3. Zero silent `.hypothesis` nodes across all 8 cases when no bridges are supplied.
4. Post-outcome isolation (`.after`) and decision-blindness (`.decision`) across all 8 cases.
5. Zero-hypothesis closure on all 3 unopposed/substitute stories (`114065`, `110046`, `78466`); honest open gaps on all 5 tension stories until explicit bridges close 100% of targets.

## Replay

```sh
(cd lib/decision-principles && lake build DecisionPrinciples.V1.NarrativeGraph && lake env lean studies/narrative-graph-v1/Cases.lean)
```
