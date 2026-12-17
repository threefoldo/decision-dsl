# What would explain the Easter visit?

[Design proposal](README.md) · [1215-lean-representation](../../nbs/1215-lean-representation.rnb.json) · [Lean proofs](Composition.lean) · [Replay](check_review.py)

## 1. What the source tells us

**HappyDB 78836 · Why drive six hours each way after planning to stay away?**

**Problem statement.** Visiting family for Easter meant a long trip. The writer says the travel time originally put them off. They changed their mind and went home for the holiday. The account gives no reason for the reversal.

**Later outcome.** The writer reported no regrets. This reaction belongs after the visit.

I checked the [project paraphrase](../../pages/problems.psv#L24) against record 78836 in the [pinned HappyDB snapshot](../../lib/decision-principles/studies/interaction/README.md#accounts-and-coding). The account was written after the trip. There is no separate before-decision interview. The original coding was made with the answer visible. We can reconstruct conditional explanations and test their logic. We cannot claim a blind prediction about the person.

The [notebook's last example](../../nbs/1215-lean-representation.rnb.json) asks how an explanation can be checked from the lowest operation to the human answer. Here the key question is whether two successful explanations supply independent evidence.

## 2. What the program actually says

The [original pair](../../lib/decision-principles/studies/reconstruction-100/cases.psv#L24) is **A** drive home and **B** stay away. **C** join by video is a [proposed rival](../../lib/decision-principles/studies/reconstruction-100/challenges.psv#L12). The [relationship clue](../../lib/decision-principles/studies/motives-100/context.psv#L24) supports investigating family contact. The writer stated no priority between contact, presence and travel effort.

The following is the complete interaction input exported by `python3 pages/case_runs.py 78836 --factors`. The full export also supplies the separate goal and motive tests. Neither the problem text nor the recorded answer enters this comparison.

~~~json
{
  "activity": "onSite",
  "limitMinutes": null,
  "limitKm": null,
  "plans": [
    {"key": "A", "channel": "inPerson",   "available": true, "minutes": 720, "effort": null,  "distanceKm": null},
    {"key": "B", "channel": "apart",      "available": true, "minutes": 0,   "effort": false, "distanceKm": null},
    {"key": "C", "channel": "liveRemote", "available": null, "minutes": 0,   "effort": false, "distanceKm": null}
  ]
}
~~~

Three limits in the [plan coding](../../lib/decision-principles/studies/interaction/plans.psv#L3) affect the explanation.

* **Availability.** The trip actually happened, and staying away was an earlier plan. Both are treated as available for reconstruction. The writer's earlier beliefs about feasibility are unknown. Video access is unspecified.
* **Consequences.** The 720 minutes follow from two six-hour drives. The model gives B no contact and treats B and C as requiring no extra effort. Staying away alone does not establish either assumption.
* **Task.** `onSite` means joint participation requires sharing a place. The source identifies a holiday visit and names no activity that required physical attendance. Treat this setting as a hypothesis.

## 3. What the shared rules establish

[Lean](../../lib/decision-principles/DecisionPrinciples/Interaction.lean#L43-L144) enumerates feasible ways to fill the unknowns. In each, it derives the same four features for each plan. With video available, contact narrows A, B, C to A, C. Preferring physical presence next leaves A. Preferring low effort next leaves C. A soft test with no hits retains its input.

| Priority in the library | Video unavailable | Video available | Video access unknown, possible / guaranteed |
|---|---|---|---|
| Contact | A | A, C | A, C / A |
| Contact then presence | A | A | A / A |
| Contact then joint activity on site | A | A | A / A |
| Contact then low effort | A | C | A, C / none |
| Low effort then contact then presence | B | C | B, C / none |

Possible means surviving somewhere. Guaranteed means surviving everywhere, including in a tie. A guaranteed survivor can still have a rival. The table shows five of seven priorities. The replay returns all seven.

**Two rows must agree.** [`onSite_same_choices`](Composition.lean) proves that, for every menu and every completion of the plans under `onSite`, joint activity after contact selects exactly the same list as presence after contact. This follows from the definition of participation. Counting those matches twice would overstate the evidence.

Change only the task to a live conversation with video available. Joint activity now keeps **A and C**, while presence keeps **A**. This identifies a way to separate the hypotheses.

Three further tests each change one field of the original input. Leaving the task unknown makes C possible for joint activity. Allowing B to include a message makes B survive the contact test in every completion. Removing certainty that the drive was feasible means a real choice between two actions is no longer assured.

## 4. Compare with the record

The writer chose **A**. Contact alone is compatible with the record. Presence singles out A in the coded menu. So does on-site participation. Low effort first excludes A. In the [CaseTrace comparison](../../pages/CaseTrace.lean#L61-L91), changing the scoring key to B changes the presence score from `single` to `contrary`. The entire interaction trace stays identical. B is a control only.

## 5. Review the six requirements

This [Decision Quality review](https://onlinelibrary.wiley.com/doi/10.1002/9781119176657.ch02) evaluates the **interpretation**, including its supporting records. The evidence column concerns what the account supports. The representation column concerns what the program and its accompanying notes capture.

| Requirement and claim | Evidence | Representation | What would settle the gap |
|---|---|---|---|
| Frame · The writer could revisit the Easter travel plan. The purpose of changing it is unknown. | partially-supported | explicit | Establish what the family or writer wanted from the visit. |
| Alternatives · A and B appear in the account. C is our probe. | supported | explicit | Keep the origin attached to each key when exporting. |
| Information · Two travel legs cost 720 minutes in total. | supported | explicit | Keep the unit conversion traceable to the account. |
| Information · A live video link was available to this family then. | unresolved | typed-hole | The plan records unknown access and a specific open question. Check both parties' access. |
| Information · Staying away precluded contact, and a shared activity required attendance. | unresolved | explicit | Identify the planned activity and other ways of participating. |
| Values and tradeoffs · Travel mattered to the initial plan. | supported | explicit | Preserve the timing of that concern. |
| Values and tradeoffs · The writer valued presence enough to accept the drive. | unresolved | omitted | Seek an independent statement or a later choice that separates the priorities. |
| Reasoning · The proposed comparisons follow from their stated premises. | supported | explicit | The proofs and controls check the model. The writer's own reasoning remains unobserved. |
| Commitment · The writer had the resources and arrangements in place when deciding. | unresolved | omitted | Look for evidence of readiness at that time. The completed visit is separate. |

**Weakest assessable link in the reconstruction — information.** The task setting makes two candidate explanations coincide, and the contact assigned to B affects which plans survive the very first test. Both assumptions go beyond the source. The frame and the named alternatives are partly assessable. The completeness of the real menu, perceived access, decisive tradeoff, actual deliberation and readiness to act remain unassessable. A later positive reaction cannot resolve them.

**Disposition — `adequate-for-bounded-DQ-review` with these qualifications.** A conditional explanation is supported. The quality of the person's decision remains open. The most useful follow-up is whether a particular activity required being there and whether a call was a real option. Even if both are known, the actor's priority needs separate evidence.

**Smallest repair.** In a new version, label the analyst's assumptions, preserve option origin and record an unknown activity when the source is silent. Keep `onSite` as a sensitivity test. Use the existing rules. The [donation audit](review.md#does-the-pilot-preserve-the-origin-of-an-option) shows why this source check also belongs in a different domain.

## Replay

~~~sh
python3 pages/case_runs.py 78836 --factors
python3 design/context-and-process/check_review.py
~~~

The check uses the pinned Lean toolchain, builds the proofs and computes the [interaction results without the answer](InteractionForward.lean). It verifies the JSON and all 15 table entries above, then cross-checks the original and available-video runs with CaseTrace. Each priority lists `possible` and `guaranteed` survivors. The original corpus is only needed to repeat the separate source inspection.
