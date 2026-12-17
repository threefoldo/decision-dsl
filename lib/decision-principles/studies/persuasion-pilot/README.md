# PersuasionForGood · Can the earlier conversation distinguish giving from keeping?

The local pilot uses DecisionPrinciples 1.7. Each case asks whether a person gives any part of a task payment to Save the Children (G) or keeps it all (K). We use donation_ee for the designated recipient. The amount is a separate record. A statement of intent in chat is never the observed decision.

## What happened

| Evidence available before commitment | Cases | Only recorded option | Only other option | Open | Always G correct | Always K correct |
|---|---:|---:|---:|---:|---:|---:|
| Explicit zero to two dollars, three known and one additional | 4 | 0 | 2 | 2 | 3 | 1 |
| Request from task pay, zero implicit, additional cases | 4 | 2 | 0 | 2 | 3 | 1 |

The other 11 conversations are controls, six known and five additional. They test timing, unclear access or reversed roles. Their conditional comparisons are visible but excluded from these totals. An open result gets no match credit. Always giving matched six of eight. Lean singled out two recorded choices, contradicted two and left four unresolved. This small, selected sample cannot establish general predictive performance or the truth of a motive.

**Eligibility correction after scoring.** Initially seven cases counted, with two matches, one contradiction and four open. In 8676 the first review showed a shortened extract and missed the payment menu at the end of turn 8690. A full-text check of all 19 prefixes found one additional explicit zero offer. The frozen cases.psv remains intact. Apply eligibility.psv to correct the offer, status and display notes. Neither the cutoff nor any recipient clue changed. The full audit verifies every forward result and score against the original artifacts.

**8676, the second contradiction.** The recipient valued help for children and questioned the charity’s reliability. Only G offered assistance. The reliability question could not distinguish the actions, so Lean retained G. The recorded amount was zero. The record does not establish how the recipient weighed doubts against possible benefits. Test the effect of uncertain delivery before treating the offer as dependable assistance.

**2244, a contradiction.** Before suggesting an amount, the recipient asked about overhead and mentioned limited funds. Reliability did not separate G and K. The library mapped limited funds to possible financial resilience. Only K was coded as preserving the whole payment. Lean favored K, yet the recorded contribution was one cent. Allow a small gift to preserve a sufficient buffer too and both survive. The source supplies no threshold for what the recipient could comfortably give.

**1540 and 13782, conditional matches.** Both recipients recognized children’s needs. Only G offered assistance in the base comparison. Both gave. When keeping the payment could also support assistance, the distinction vanished. Neither participant was shown an explicit zero in the usable prefix. Their matches depend on taking the option to decline as available.

**497, 15413 and 2543, questions about trust.** The existing library connects doubts to a wish for reliability. Neither action by itself establishes whether the charity is reliable. Do not convert a question about overhead into a refusal. In 3854 the first reply already disclosed reluctance. The usable prefix contains no recipient clue.

## Selection and evidence

Local ConvoKit archive dialogue-persuasion-for-good/persuasionforgood.zip, underscore directory only. See sample.py for the SHA-256. The 1,017 conversations form 337 connected groups across both participant roles and normalized duplicate transcripts. One group contains 573 conversations. The deterministic group split leaves 938 development and 79 reserved conversations. No reserved case entered this pilot. Ten additional groups and nine previously reviewed dialogues give 19 cases from 17 groups. The split is by group, so the reserve is smaller than 20 percent of records.

The initial search and the original nine cutoffs are under data_processing/experiments/local-choice-search. We rechecked them for first willingness, including ambiguous replies and conditional offers. The three known explicit cases keep their original cutoffs. The six other known records stay as controls. Timing exclusions depend on reading the transcript. Cases 14230 and 16017 were treated conservatively because agreement or task wording was ambiguous. The additional requests were missed by the narrow zero-to-two-dollar search. One revised scan searched for a contribution and payment in the same fundraiser turn on the development split only. It identified 418 leads beyond the original nine, including 412 outside this pilot. It recovered the four conditional requests and marked two initially excluded cases. One was 8676. In 16017 the first clear payment range followed a statement of willingness. Keep that case excluded. The 412 additional leads require timing and source review. The scan cannot count them as valid comparisons.

The current session used decision-translate to code source cues from the recipient only. Full chat was available for the timing audit. The nine earlier amounts were known. The ten additional outcome fields were withheld until coding and Lean predictions were saved. There was no independent reader. This is a development study with a separate scoring step. No training or model call is needed for replay.

## Reading the files

PLAN.md and protocol.sha256 pin the approach, group assignments, selection code and shared Lean comparison. In cases.psv, through is the inclusive last usable global utterance ID. Stop is the first excluded recipient disclosure, or a dash when absent. Offer references an earlier fundraiser turn. Source clues cite recipient turns. Situation and timing are paraphrases for review only. The pre-score artifact forward.json and the case inputs are pinned by inputs.sha256. The remaining files amounts.json and scores.json store the separate outcomes and comparisons.

The shared CaseTrace.lean driver calls the existing suggests, serves, predict, suggestsMotive and comparePriorities rules. The experimental evidenceContrast function retains both actions when no supported reason separates them or when reasons disagree. Missing priority information stays missing. A motive path generated from a route alone has no independent support. Scoring uses assess after prediction. Remove the evidence, change the rival’s routes, swap the menu, and flip the observation separately. Swapping or changing the answer must leave the forward option set invariant. All 19 cases passed these checks.

## Replay from the repository root

```sh
(cd lib/decision-principles && lake build && lake env lean studies/persuasion-pilot/Checks.lean)
python3 lib/decision-principles/studies/persuasion-pilot/replay.py
python3 lib/decision-principles/studies/persuasion-pilot/replay.py --archive ../paper-copilot/data/decision-corpus/dialogue-persuasion-for-good/persuasionforgood.zip
```

The first Python command checks the frozen inputs, Lean traces, changes to the premises and scores offline. The second also verifies the original archive hash, cohort selection, speaker roles, evidence boundaries and recorded amounts. For the corrected eligibility totals run the following two checks with the local archive.

```sh
folder=lib/decision-principles/studies/persuasion-pilot
archive=../paper-copilot/data/decision-corpus/dialogue-persuasion-for-good/persuasionforgood.zip
python3 "$folder/audit.py" "$archive"
python3 "$folder/rescreen.py" "$archive" --ids
```

The audit checks for an explicit zero range throughout every available prefix and reruns the 19 comparisons. The second command lists potential development records without scoring them. Neither command overwrites the saved run. The one-time freeze and reveal modes are for initial artifact creation. Future revisions belong in a new study.

## Decision

Retain the comparison as experimental. No new behavioral principle qualifies for admission. Test the distinction between retaining every cent and retaining enough for a need. Seek independently supported limits and evidence about whether a contribution would achieve its aim. Keep other datasets and the reserve untouched until the next comparison is fixed.
