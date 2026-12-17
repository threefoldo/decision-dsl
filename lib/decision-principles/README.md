# Lean library of decision principles, version 1.6.0

Use the [decision reconstruction checklist](RECONSTRUCTION.md) to explain an observed choice with the v1 rules and audit the assumptions behind the explanation.

Build with `lake build` and use `import DecisionPrinciples.V1` for the complete version 1 API. The package brings together general decision rules, the published theory catalog, and a way to retain the choices compatible with incomplete evidence. Each worked explanation identifies the choice, the person's stated reasons and the assumptions needed to connect them. [Decision principles and sources](FOUNDATIONS.md) · [Three-dataset study](studies/cross-dataset-v1/README.md)

For the experimental [NarrativeGraph design](../../design/narrative-graph-v2/DESIGN.md), use `import DecisionPrinciples.V2`. [Prepare and review the observations](../../data_processing/narrative_extraction/README.md) upstream, then [build and replay a decision program](studies/narrative-graph-v2-2/README.md). The shared [binary comparison operations](DecisionPrinciples/V1/Process.lean) can also be imported with `import DecisionPrinciples.V1.Process`. The [earlier event study](studies/narrative-graph-v2-1/README.md) retains its frozen inputs and results.

After a bad day, a person may seek a small pleasure or a change of scene. Version 1.1 adds common-sense rules for considering that motive and tracing it through conversation, a film, food, or browsing to the particular experience the actor might value. In the coffee-shop case, the shared reward of coffee explains stopping; the anticipated pleasure of browsing may help explain going inside. [Mood-repair rules](DecisionPrinciples/MoodRepair.lean) · [Worked reconstruction](RECONSTRUCTION.md#two-applications)

Version 1.2 adds a shared rule for choosing means to an end. Each case supplies only plans, resources and hypothesized goals. The library tests feasibility, derives which plans can serve each goal and applies the goals in priority order, preserving ties. [Shared rules](DecisionPrinciples/MeansEnd.lean) · [Three cases using the same rules](studies/everyday-motives/Examples.lean)

Version 1.3 adds backward reconstruction from partial information. The shared rules generate candidate motives, replay them against the same menu and retain both evidence and competing explanations. [All worked examples](studies/EXAMPLES.md) · [Reconstruction API](DecisionPrinciples/Reconstruction.lean)

Version 1.4 adds evidence checks, reusable rules for situational cues and competing routes, and a [100-decision review](studies/reconstruction-100/README.md). [Case ledger](studies/reconstruction-100/LEDGER.md) · [Lean rules](DecisionPrinciples/Evidence.lean)

Version 1.5 tests how a deeper motive could support several immediate objectives. The new rules compare competing priorities and retain unresolved alternatives. [100-case replay](studies/motives-100/README.md) · [Lean API](DecisionPrinciples/Motives.lean) · [Coffee and family visit examples](studies/motives-100/Examples.lean)

Version 1.6 searches for missing reasons when alternatives remain tied. It tests competing hypotheses and keeps agreement separate from evidence. [Gap discovery and transfer checks](studies/gaps-100/README.md) · [Lean API](DecisionPrinciples/Gaps.lean)

## Requirements and deferral

| Lean definition | Decision principle | Where the principle stops |
|---|---|---|
| `DecisionDSL.preservesPrerequisite` | When the actor requires something before an act, waiting preserves the requirement. Acting in the present setting requires checking whether the prerequisite is met. | Mere interest in a condition does not establish a prerequisite. An unknown condition stays unknown. Deferral implies no future commitment. |
| `DecisionDSL.chooseByRequirement` | Select the sole offered option known to satisfy a binding requirement when every distinct rival violates it. | Two eligible options, an unresolved rival, or no eligible option leave the choice open. A trade-off between preferences needs another rule. |

Lean proves that the returned option satisfies the requirement and that each distinct offered rival violates it. These guarantees apply across option types. [Lean definitions and theorems](DecisionPrinciples/Requirement.lean)

## How the chain was extracted and reused

- **Donation 16208.** Asked about giving from a task payment, the speaker said they wanted to review the website with their daughter and donate there together. The observed choice was $0 now. We interpret the intended occasion as a prerequisite for this gift. Every positive task amount gives through a different channel. Zero preserves the plan. The formalization models the $2 offer in whole cents. [Source, turns 11–14](../../learning/notebooks/decision-dsl/functional-v0.6/data/heldout-2/inputs/batch-2.jsonl#L1) · [Executable reconstruction](studies/requirements/Examples.lean)
- **Donation 19183.** This speaker asked how funds were used and said they wanted to look into the charity further before deciding. When offered a smaller gift, they left a later donation open. Here the prerequisite is completing the speaker's own review. The program applies the same two rules to the timing alternatives *commit now* and *leave open*. Changing the review to complete removes this basis for a unique decision. [Source, turns 12–24](../../learning/notebooks/decision-dsl/functional-v0.6/data/heldout/inputs/batch-2.jsonl#L4) · [Executable reconstruction](studies/requirements/Examples.lean)

Both sources are historical development cases. Their recurrence is evidence for a candidate abstraction within donation decisions. The [appointment example](studies/requirements/Examples.lean) exercises the selection rule in another domain using authored inputs. Empirical transfer to another domain and broad coverage of human behavior remain unmeasured.

## Allocation and exchange

| Lean definition | Decision principle | Evidence and limits |
|---|---|---|
| `DecisionDSL.allocateByPriority` | Exchange low-priority goods for high-priority goods when the parties have complementary priorities. | CaSiNo dialogues 3 and 6. Giving up the entire stock can fail when a party needs a reserve. |
| `DecisionDSL.evenDivisions` | When both parties seek a near-equal division, minimize the difference in whole units. | Dialogue 3 raises the problem of dividing an odd stock. With three units, two divisions remain. Equality as a motive needs separate evidence. |
| `DecisionDSL.returnConcession` | When the actor intends to repay a prior concession, favor its giver on an open issue. | Dialogues 2–4 include stated reasons for yielding on a second issue. The bounded check found no qualifying directional cue. |

The generic definitions depend on quantities, priorities and parties. The campsite adapter binds these concepts to resources and dialogue roles. Lean proves stock conservation and a difference of at most one unit for every proposed even division. [Lean definitions](DecisionPrinciples/Allocation.lean) · [Extraction, complete example, check results and counterexamples](studies/casino/README.md)

## Published decision principles and behavioral theories

Use `import DecisionPrinciples.Foundations` for the executable general principles, the 83-entry source inventory and the comparison theorem. The catalog documents which theories supply a numerical choice rule, which identify potentially relevant reasons, and which measure characteristics of a person. [Library guide and sources](FOUNDATIONS.md) · [Data replay and worked example](studies/foundations/README.md)
