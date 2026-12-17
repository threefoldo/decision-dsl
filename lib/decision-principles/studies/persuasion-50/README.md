# PersuasionForGood · first 50 additional conversations

Can the same financial concern support giving a little and keeping everything? Does a question about a charity’s spending mean the recipient will decline? The comparison tests what can be inferred from the earlier conversation. No rule was promoted.

## Results

A match means Lean selected only the recorded choice. Contrary means Lean selected only the other choice. Both surviving means open, worth no match credit. G means a positive recorded donation and K means zero. The 23 timing controls receive diagnostic runs outside these totals.

| Offer before commitment | Rules | Match | Contrary | Open | Always G correct | Always K correct |
|---|---|---:|---:|---:|---:|---:|
| Explicit zero, 8 | Pilot | 2 | 3 | 3 | 4 | 4 |
| | Reserve only | 2 | 2 | 4 | 4 | 4 |
| | Delivery only | 2 | 3 | 3 | 4 | 4 |
| | Both changes | 2 | 2 | 4 | 4 | 4 |
| Declining assumed, 19 | Pilot | 4 | 1 | 14 | 13 | 6 |
| | Reserve only | 3 | 1 | 15 | 13 | 6 |
| | Delivery only | 2 | 0 | 17 | 13 | 6 |
| | Both changes | 1 | 0 | 18 | 13 | 6 |

**Budget.** 17466 cited tight finances and gave a quarter. 1959 also described limited cash and kept the payment. The pilot protected the full payment and picked K twice. If a small gift can leave enough, both actions can meet that goal. Neither prefix gives a minimum. The revision loses one match and removes one contradiction.

**Delivery.** 8220 and 18784 raised spending concerns and gave. 16166 questioned allocation and kept the payment. All three also recognized a need. Under assured delivery the opportunity to help singled out G. If the transfer fails, neither option helps, leaving G and K. The revision removes two matches and one contradiction. If delivery is always uncertain, all 27 comparisons stay open. Granting both options equal access to help also leaves all 27 open.

**Remaining contradictions.** 14917 and 7681 recognized children’s needs and gave zero. Their earlier statements provide no independent priority, minimum or delivery doubt that explains the difference. The rule connecting need to possible care cannot by itself establish a willingness to spend.

**Original pilot, separate comparison.** Using the corrected eligibility for 8676, eight earlier comparisons go from two matches, two contrary and four open to one match and seven open. Both prior contradictions (2244 and 8676) and a match (1540) become open. 13782 stays a conditional match. This is a check on the examples that motivated the changes.

## Why a new unique choice was impossible

After scoring, we checked all eight combinations of seeking a benefit, protecting a reserve and questioning delivery. For this two-plan menu with an unknown minimum, Lean proves in Inclusion.lean that the revised result must equal the pilot result or contain both options. Needing the full payment and successful delivery remain possible under every combination. This comparison tests how fragile a conclusion is. Repeating it with more unknown minimums cannot resolve a single tie.

A separate synthetic check gives a condition under which a tie can break. Suppose both goals matter, delivery is assured and an independent statement establishes that one unit is enough to keep. A partial gift meets both goals. Keeping the entire payment meets only one. Lean then selects the gift in either priority order. None of these 50 cases supplies that minimum.

## How the comparison works

The local archive and split are pinned by the [pilot](../persuasion-pilot/README.md). Of 938 development conversations, 412 outside the pilot matched the broader search. The queue has 164 connected groups. Of the 412, 174 had wording suggestive of zero. This filter can miss punctuation and includes late offers. A possible earlier reply can be a greeting. Neither flag determines eligibility. Review the first 50 by the hash order in PLAN.md, including four seen earlier. There are 21 groups, with 30 cases in group 0. Participants can recur across studies. The remaining 362 await review. The reserved 79 stayed outside coding and scoring.

The translator saw full chat when checking timing. The first willingness, refusal, condition or amount for this request ends the prefix before that whole turn. cases.psv contains the problem, timing notes and global turn IDs. Only prior recipient cues and signals enter Lean. No independent reader checked these judgments. 10225 relies on extending the fundraiser’s example to the recipient. 20043 explicitly requested the whole payment, so access to a partial gift is hypothetical. Neither yields a unique result. The recorded donation_ee of 20.0 for 19922 has uncertain units. It counts as positive. Excluding it leaves one match, two contrary and four open in the revised explicit group.

The frozen CaseTrace driver computes the pilot results. Run.lean converts cues to possible goals via suggests and suggestsMotive. A positive gift is represented by spending one of two abstract units, the smallest model distinguishing some left from all left. The amount is never an input. A full transfer would exhaust both units. Checks.lean also tests that plan and other budgets. Sufficiency.lean compares feasible plans, tests the points where a reserve becomes insufficient, and tries both priority orders. Delivery is assumed unless questioned. Reliability concerns never force refusal. No prefix established a minimum, so both levels are tested. Changing only the observed key can change the score from assess. It cannot change the forward computation.

protocol.sha256 pins the plan, queue and comparison code. inputs.sha256 pins the 50 coded inputs, forward.json and scoring scripts before reading donation fields. scores.json and counts.json record the separate comparison with amounts.json. pilot-comparison.json records the earlier cases. No training or model calls are used during replay.

## Reproduce from the repository root

```sh
(cd lib/decision-principles && lake build && lake env lean studies/persuasion-50/Checks.lean && lake env lean studies/persuasion-50/Inclusion.lean)
folder=lib/decision-principles/studies/persuasion-50
python3 "$folder/replay50.py"
archive=../paper-copilot/data/decision-corpus/dialogue-persuasion-for-good/persuasionforgood.zip
python3 "$folder/replay50.py" --archive "$archive"
```

The offline command recomputes both sets of results, including changed assumptions, menu order, missing evidence and answer reversals. The archive check also recomputes the queue, validates speaker roles and timing references, and verifies recorded outcomes. The screen script can show the reviewed transcripts locally with the archive path followed by `--review 1 50`. Keep the raw dialogues local.

## Next test

Review queue positions 51–100 without replacement. Distinguish questions about where money goes from an expressed belief that the transfer will fail. Look for an independently stated spending limit or an explicit link between the beneficiary and an outcome the recipient wants. Freeze these distinctions before scoring. A reduction in contradictions alone cannot justify promotion.
