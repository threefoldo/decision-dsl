# PersuasionForGood · completed dataset round

**Decision.** The recipient can give some of the task payment to Save the Children (G) or retain it all (K). Compare only the sign of the separately recorded donation_ee. Every choice is a conditional test of what follows from earlier clues. The library remains at 1.7. No rule was promoted.

## What happened

| Sample | Reviewed | Zero offered | Declining assumed | Excluded |
|---|---:|---:|---:|---:|
| Pilot, corrected | 19 | 4 | 4 | 11 |
| First 50 | 50 | 8 | 19 | 23 |
| Remaining development hits | 362 | 58 | 153 | 151 |
| Development miss audit | 10 | 0 | 1 | 9 |
| Reserved hits | 56 | 8 | 29 | 19 |
| Reserved miss audit | 10 | 0 | 1 | 9 |
| All reviewed | 507 | 78 | 207 | 222 |

The 285 eligible decisions include two missed requests. The totals count records. Performance comparisons below keep the two audits, the older pilot and the first 50 separate.

| Eligible hits | Comparison | Match | Contrary | Open |
|---|---|---:|---:|---:|
| Development, 211 | Pilot | 39 | 27 | 145 |
| | Reserve and delivery | 28 | 18 | 165 |
| | Refined | 37 | 23 | 151 |
| | Affirmative support required | 1 | 0 | 210 |
| Reserved, 37 | Pilot | 7 | 6 | 24 |
| | Reserve and delivery | 5 | 3 | 29 |
| | Refined | 7 | 5 | 25 |
| | Affirmative support required | 1 | 0 | 36 |

Always giving matched 124 of 211 and 28 of 37. Always keeping matched 87 and nine. Ties get no match credit. In the explicit reserved group the refined test matched one, contradicted one and left six open. For the other 29 it matched six, contradicted four and left 19 open. Missing evidence and equal benefits left all 248 main comparisons open. Every unique refined result therefore depends on giving being the only opportunity to help. Three eligible development amounts exceeded two (19716, 14250 and 19310). Their units are uncertain. All three remained open under every main comparison.

**The four changed reserved decisions.** In 5947 and 10700 recipients asked about spending or transparency and gave. In 6730 and 2350 recipients asked about trust or timeliness and kept the payment. Treating a question as compatible with assumed delivery restored a giving prediction in all four. This recovered two matches and two contradictions compared with the first revision. In development the corresponding 14 changes restored nine matches and five contradictions.

**A limit on the inference.** In 14810 the recipient recognized suffering and said that sending money would fail to help. The pilot selected G. Removing that benefit left both choices possible. Without a distinct reason to keep money, the rules cannot conclude K. In 13164 a recipient recognized limited resources and explicitly believed even a small gift could help. This was the only reserved case that singled out the recorded choice under the stricter delivery assumption.

**Evidence gaps.** Among 211 development comparisons, 139 supplied neither care nor budget evidence, and six supplied both. Among the 37 reserved comparisons, 22 supplied neither and two supplied both. No reserved prefix established a reserve requirement. Only 18538 in development indicated room to spare before proposing a gift. We coded the statement that only a little was affordable as evidence that a partial gift could fit. That interpretation is provisional. The person gave ten cents. Knowing that a small gift fits still supplies no independent goal of helping.

**Disposition.** Keep the pilot as a reference comparison. Reserve sufficiency and delivery remain experimental. The refined question rule restored contradictory predictions along with matches. Requiring affirmative evidence almost always abstained. Reject using a question or failed means as automatic evidence of refusal. None qualifies for promotion without independent coding and transfer to another source. A future test should look for a documented alternative use of money, such as a planned expense or a different beneficiary, before the commitment. The reserve is now used and cannot serve as fresh validation for such a change.

## Inventory and sampling

inventory.psv records every source root, connected group, split, earlier exposure, original hit, first revised hit, study, batch, screening reason and decision key. A root locates a conversation in the underscore directory of the pinned local ConvoKit archive. Each case uses the designated recipient and one final recorded choice. The timing boundary is in its study’s case record. The [pilot](../persuasion-pilot/README.md) documents the 337 groups, duplicate handling, and the correction to 8676. Related conversations stay together. The largest group accounts for 186 of the remaining 362 development hits. The 56 reserved hits span 43 groups. Counts are per conversation.

The original search found nine cases. The revised payment and contribution filter matched 425 development and 56 reserved records. Seven of the original nine matched it. Four further pilot cases also fell outside it. The remaining 412 development hits were split into the [first 50](../persuasion-50/README.md) and 362 in batches of at most 50. The reserve hits were processed in one fixed pass, with batch labels for the first 50 and final six. Of 507 development misses outside the pilot and 23 reserved misses, we checked the first ten by hash in each split. In 5725 the appeal mentioned money earned on the task. In 11871 the fundraiser suggested copying their own use of earnings. Each supplied a conditional comparison and neither distinguished the actions. The other 497 development and 13 reserved misses received automatic screening only. Their eligibility remains unknown.

## Evidence and replay

PLAN.md defines the cutoff. The local translator reviewed abbreviated recipient turns and offer excerpts with longer text checks on selected cases. Full chat was accessible. Some later statements of intent were visible. This was a single-reader translation, with no independent source adjudication. Case topics and supplemental context.psv paraphrases are display material. Every input cites turns, and none receives the recorded outcome. No model was trained. The final round used one interactive translation session, with no external model API calls. Individual interactive inference counts were unavailable. Review and preparation through the outcome comparison took approximately eight minutes by the workspace clock. Earlier rounds did not record comparable timing.

The reviewed text files give the queue position, a compact turn code and a display topic. Numbering starts at zero within each dialogue. The first number excludes that turn onward. A dash retains the whole exchange. Letters followed by turn numbers identify an explicit zero offer (z), conditional request (r), beneficiary need (n), budget pressure (b), room for a partial gift (s), needing the whole payment (h), information question (q), doubt (d), expected failure (f) or belief in effective help (t). A trailing x excludes an uncertain exchange. translate.py checks speaker roles and expands these offsets to global IDs. Offer and topic text stay outside Lean.

The protocol checksum pins the translation, scoring, and rule code. Separate development and reserve checksums pin each set of inputs and predictions before reveal. results.sha256 covers the reconciliation and scored outputs. The first two comparisons reuse CaseTrace and the first follow-up’s Run.lean unchanged. Delivery.lean adds the refinement, stricter test and rival with equal benefit. Score.lean applies assess to each answer and its opposite. A reversed menu must preserve the set of choices. Removing evidence must restore both options. The offline replay checks every saved result.

```sh
cd lib/decision-principles
lake build
lake env lean studies/persuasion-final/Delivery.lean
python3 studies/persuasion-pilot/replay.py
python3 studies/persuasion-50/replay50.py
python3 studies/persuasion-final/finish.py
archive=../../../paper-copilot/data/decision-corpus/dialogue-persuasion-for-good/persuasionforgood.zip
python3 studies/persuasion-final/finish.py --archive "$archive"
```

The last command also verifies the archive hash, grouping, filters, sample order, speaker roles, evidence boundaries, case records and recorded donations. It cannot validate the interpretation of each statement. Keep raw conversations local.
