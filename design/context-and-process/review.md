# Where DecisionDSL loses a distinction

[Design proposal](README.md) · [Proposed contract](contract.md) · [Read-only audit](audit.py)

**Repository review · 15 December 2026.** The strongest evidence for a two-part design comes from two opposite tests. Change the process on one context and the conclusion can reverse. Keep the process fixed and distinct situations can become identical at its input.

## What the trace actually says

The [source paraphrases](../../pages/pfg_turns.psv#L9-L23) for PFG-15830 include an earlier wish to learn more and a later requirement to verify. The forecast ends at turn 15850. The explicit condition, time shortage and refusal occur at 15851. In the saved input, `actor.researchPlan` and `scope.plan` coexist with `verifyFirst` from a different earlier coding of the wish. Treating the plan as a prerequisite is an interpretation. The two codes do not provide independent evidence.

The [shared profile](../../lib/decision-principles/studies/properties-v1/profiles/shared.json#L89-L93) and [study profile](../../lib/decision-principles/studies/properties-v1/profiles/comparison.json#L350-L386) give this path for the default `bounded` output.

1. No binding requirement is active. G and K both pass eligibility.
2. With `considerPlans` on and no recorded clearance or method question, the gates derive `scheduledReview → planApplies → decisionReview`. This gate responds to the absence of a recorded exception. It does not prove the review is unfinished.
3. [`currentCheck`](../../lib/decision-principles/studies/properties-v1/profiles/shared.json#L406) tests for a known false `participates` property. G participates and fails this comparison. K passes. Both remain possible actions.
4. With `prioritizePlans` on, `priorityReview → localChange → direct → opportunity → bounded` carries that reason to the final output. No actor-supplied priority edge decides this case. The precedence comes from the routine.
5. The separate [abduction](../../lib/decision-principles/DecisionPrinciples/Abduction.lean#L52-L54) path for verification still needs two premises. The check must remain unmet and waiting must allow a later review. The [direction function](../../lib/decision-principles/DecisionPrinciples/Abduction.lean#L85-L86) can return a direction with outstanding gaps. The winning property comparison uses a different path.

**Design consequence.** Show three things separately on a case page. Which action survived? Which claims were necessary? Which precedence came from the actor, the domain or a hypothetical setting? A later justification can be valuable in a retrospective explanation even when absent from the earlier input.

## How much can a new rule recover?

I grouped the 247 PersuasionForGood programs using the existing [anonymous control](../../lib/decision-principles/studies/properties-v1/controls.py#L13-L26). It replaces source identities and masks three kinds of reference text, preserving whether each is present. I retained all seven input views, options, parameters, claims and list order. Within every group, the model, settings, option keys, all computed views apart from source labels, and complete Lean property traces were identical. Input and forecast digests naturally differ when identifiers differ.

| Grouping for the same 247 G/K records | Distinct inputs | Groups with both answers | Cases in those groups | Minimum wrong or open |
|---|---:|---:|---:|---:|
| Current property program, references masked | 162 | 15 | 90 | 33 |
| Same grouping plus explicit versus assumed availability of K | 175 | 15 | 81 | 30 |

For a group with `g` gifts and `k` cases of keeping, a single deterministic forecast has at most `max(g,k)` unique matches. It must miss or leave open at least `min(g,k)`. Summing these smaller counts gives the last column. It bounds agreement on this finite sample with these inputs. It says nothing about expected performance on new people. A stochastic model can describe variation, but has no evidence here for which person will take which action.

The first grouping has 75 open results, eight matches and seven mismatches **within the 90 cases** under `bounded`. The second reproduces the [earlier study's counts](../../lib/decision-principles/studies/repair-v1/README.md#final-test-of-the-26-remaining-mismatches) using menu origin from [verification records](../../lib/decision-principles/studies/verification-v1/comparisons.jsonl). Restoring this field distinguishes contexts. It does not show that menu origin predicts an action.

One pair makes the difference concrete. In [2813](../../lib/decision-principles/studies/persuasion-50/cases.psv#L41), the offer explicitly included zero. In [15952](../../lib/decision-principles/studies/persuasion-final/development.psv#L221), declining was assumed possible. Both recipients expressed approval and asked about use of funds. In [the exchange coding](../../lib/decision-principles/studies/repair-v1/exchanges.psv) both got a numerical answer and the same broad reaction code. The masked programs coincide. The default has no direction for either. The records are K and G respectively. Forcing a preference from the menu label would be unwarranted.

Two limitations matter. Other datasets' A/B labels refer to different actions, so the grouping excludes them. Also, among 161 clear chat positions, **33 differ from the donation field**. That count concerns two targets and is unrelated to the numerical lower bound of 33 above.

## Does the pilot preserve the origin of an option?

The [layered pilot](../../lib/decision-principles/studies/layered-context-v1/README.md) exposes an error that an answer comparison cannot detect. The donation [input adapter](../../lib/decision-principles/studies/persuasion-pilot/replay.py#L35-L45) sets `basis` according to the presence of a budget signal. This field describes a [motive clue](../../lib/decision-principles/DecisionPrinciples/Motives.lean#L75-L92). The [pilot projection](../../lib/decision-principles/studies/layered-context-v1/apply_cases.py#L192-L218) uses it for the second option's origin and assigns the first option `observed` by position.

I compared the 247 donation menus with their [original offer codes](../../lib/decision-principles/studies/verification-v1/programs.py#L40-L57), including the pilot eligibility corrections. G means giving a positive amount and K means keeping all of the payment. The offer codes distinguish a range explicitly including zero from a request where the study assumes that declining is possible.

| Source menu | K labeled observed | K labeled assumed | Total |
|---|---:|---:|---:|
| Explicit zero | 6 | **64** | 70 |
| Request only | **6** | 171 | 177 |

The [study's wording check](../../lib/decision-principles/studies/persuasion-final/translate.py#L7-L22) agrees with all 247 cited fundraiser turns in the pinned archive. The replay checks speaker, conversation and timing as well. This verifies the recorded references and the text pattern at the cited offer. It cannot establish everything the recipient considered.

**70 labels disagree with the offer codes.** For instance, [2813](../../lib/decision-principles/studies/persuasion-50/cases.psv#L41) and [15952](../../lib/decision-principles/studies/persuasion-final/development.psv#L221) both get `assumed`. Only the first offer explicitly includes zero. A mention of zero establishes wording. The person's perceived freedom to decline is a further question.

The [read-only replay](check_review.py) changes just K's label in memory, then reruns the five frozen policies. **All 1,235 forecast summaries agree with the originals.** The [Lean proof](Composition.lean) goes further. For any policy, hierarchy and context, changing option `basis` alone preserves the entire return value of `evaluate`, including errors. [Conversion to an alternative](../../lib/decision-principles/DecisionPrinciples/V1/LayeredContext.lean#L100-L116) retains keys, flags and measures. A label change still changes the input digest and the researcher's interpretation of the comparison.

**Where to test.** The [pilot control](../../lib/decision-principles/studies/layered-context-v1/apply_cases.py#L609-L633) reverses options after projection. Moving the [same change](../../lib/decision-principles/studies/properties-v1/controls.py#L46-L56) before projection and restoring display order afterward changed 235 of 247 contexts. The assumed label followed the second position. Binding the offer code to the action key in the replay reduced that count to **zero**. These 235 order-sensitive contexts and the 70 disagreements with source codes measure different things.

**Repair the adapter in the next version.** Use the original offer code and action key for menu origin. Keep clue support with the clue. Retain separate fields for mention, perceived access and actual feasibility. Apply both source and reordering tests before accepting a binding. These counts concern donation offer codes only.

### Which version of 15830?

The [hand-built example](../../lib/decision-principles/studies/layered-context-v1/Check.lean#L140-L182) and [batch study](../../lib/decision-principles/studies/layered-context-v1/summary.json) use different bindings and policies. This is why a trace needs the versions of both parts.

| Run on 15830 | Result | What accounts for it |
|---|---|---|
| Hand-built, strict | Conflict, G and K | The example binds `values_cause` to the concern expressed at 15837 and tests it against the wish to learn more. |
| Batch, strict | No reason, G and K | No distinguishing vote fires from the projected evidence. |
| Batch, ordered priors | K | The leading caution and review reasons use defaults. The order comes from policy. There are no actor priority edges. |

The first two outputs have the same keys and different explanations. The last row and the [earlier bounded policy](#what-the-trace-actually-says) both match K by different routes. None establishes an earlier personal veto. This is a [Decision Quality](decision-quality.md) question about information and values as well as a software question about trace identity.

## What to carry forward

| Existing work | Keep | Change in a new version |
|---|---|---|
| [Search proposal](../search-v2.4/PROPOSAL.md#2-three-parts-of-the-representation) and [earlier process discussion](../process-v0.1/DISCUSSION.md#2-behavioural-equivalence-is-not-process-equivalence) | Bound the search. Find a case where surviving explanations disagree. | The older search can see the answer. For a library test, generate all candidate traces blind. Any exploration prompted by the record becomes development work. Follow the [current translation contract](../../.claude/skills/decision-translate/SKILL.md). |
| [Foundations](../../lib/decision-principles/FOUNDATIONS.md) and [core review](../../learning/lean-core/README.md#what-counts-as-an-axiom) | Frames, claims, decision episodes, formal operations on choices and beliefs. The audited builds declared zero project axioms. | Make selected operations callable from typed tasks. The catalog's 83 frameworks are sources of hypotheses. A catalog edge or a proved computation cannot validate a behavioral assumption. |
| [CaseTrace](../../pages/CaseTrace.lean#L110-L145), [Evidence](../../lib/decision-principles/DecisionPrinciples/Evidence.lean) and [Priority](../../lib/decision-principles/DecisionPrinciples/Priority.lean) | Separate forward and scoring modes, rival goals, ties, scoped orderings and evidence credit. | The binary contrast assumes both actions feasible. Record actual and perceived access. Keep the origins of proposed routes and priorities with the steps using them. |
| [Effectiveness](../../lib/decision-principles/DecisionPrinciples/Effectiveness.lean#L13-L27), [Consequences](../../lib/decision-principles/DecisionPrinciples/Consequences.lean) and [FollowThrough](../../lib/decision-principles/DecisionPrinciples/FollowThrough.lean) | Separate expectations, plans, other speakers and later outcomes. Check intermediate links. Freeze successive forecasts. | Expose these as reusable context descriptions and routines so that new studies can share an input format. |
| [Properties](../../lib/decision-principles/DecisionPrinciples/V1/Properties.lean), [driver](../../pages/PropertyTrace.lean) and [runner](../../lib/decision-principles/studies/properties-v1/runner.py) | Data-defined gates, eligibility, comparison families, priority and explicit intermediate results. | Phase belongs to an observation. Option values lack their own source and timing fields. Inline models are useful for experiments. Require a frozen reference for scored tasks, with a visible derivation for fields added by `metadata`. |
| [Input mapping](../../lib/decision-principles/studies/properties-v1/inputs_map.py) | A reproducible compatibility projection from the earlier study. | Preserve the original distinctions in context. Of 812 option feature codes, 119 present and two expected map to true. Eight possible and 585 unknown map to null. The other 98 are absent. Use the collapsed values only where a routine explicitly requests that interpretation. |

The merged comparison profile declares 167 facts, 20 definitions, 20 parameters, 26 individual comparisons and eight families with 61 bindings. **Five operations** compose 107 steps into 81 outputs, including controls. Most steps collect reasons or use the first supported group. Only six programs contain an explicit priority claim in `claims`. The absence of an order here is a limitation of the coding. It gives no evidence of indifference.

## How to judge scale

The [property replay](../../lib/decision-principles/studies/properties-v1/README.md#what-was-verified) reproduces 406 × 81 earlier comparisons after normalizing repeated event reasons. Eleven individual setting changes alter the default survivors for 63 distinct programs. This is strong support for reusing comparisons and testing process assumptions independently. The 81 outputs are alternatives explored on known cases. Selecting the matching one after seeing a record overstates predictive performance.

| Development comparison | Unique matches | Mismatches | Open |
|---|---:|---:|---:|
| [Initial verification](../../lib/decision-principles/studies/verification-v1/README.md) | 78 | 39 | 243 |
| [Retrospective bounded policy](../../lib/decision-principles/studies/repair-v1/README.md) | 162 | 26 | 172 |

Both rows cover 360 records. Another 46 lack a choice. In the second row, 163 open results have no distinguishing reason and nine have competing directions. All 26 mismatches are donations. A missing direction can reflect missing evidence, equal options, a gate that never activated or a missing operation. A new rule is only one possible repair.

The [trait study](../../lib/decision-principles/studies/foundations/README.md#big-five-in-negotiation) cautions against turning a personal measurement into an action rule. On the same 100 decisive offers, the proposed agreeableness rule matched 42, while the development-majority action matched 56. Another 16 offers produced a tie. Keep the measurement available and the unsupported link experimental.

## Replay the audit

Run from the repository root. The audit script reads saved traces and checks case alignment, forecast digests and within-group equality. It performs no decision inference. The study replay reruns Lean. The original corpus is only needed for the optional source check below.

~~~sh
python3 design/context-and-process/audit.py
python3 design/context-and-process/check_review.py
python3 design/context-and-process/rooms.py
study=lib/decision-principles/studies/properties-v1
python3 "$study/replay.py"
python3 "$study/test_properties.py"
work=$(mktemp -d)
python3 "$study/runner.py" --program PFG-15830 > "$work/context.json"
python3 "$study/runner.py" --forward < "$work/context.json" > "$work/forecast.json"
python3 "$study/runner.py" --inspect bounded < "$work/forecast.json"
python3 "$study/runner.py" --compare K < "$work/forecast.json"
python3 "$study/runner.py" --compare G < "$work/forecast.json"
~~~

The same saved forecast gives `single` against K and `contrary` against G under `bounded`. See also the [source audit](../../lib/decision-principles/studies/repair-v1/README.md#replay), [numerical replay](../../lib/decision-principles/studies/foundations/README.md#reproduce) and [follow-up study](../../lib/decision-principles/studies/follow-through/README.md). Source checks can verify references, timestamps and speaker roles. Independent review of the interpretations is still needed.

For the optional offer check, supply the local dialogue archive. The command returns aggregate counts and omits the source text.

~~~sh
python3 design/context-and-process/check_review.py --archive \
  ../paper-copilot/data/decision-corpus/dialogue-persuasion-for-good/persuasionforgood.zip
~~~
