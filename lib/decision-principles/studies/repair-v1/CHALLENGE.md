# Challenge the two repeated assumptions

## Question after the first policy comparison

All 26 remaining mismatches under `bounded` were donations. In 23 the only leading reason was care and in three it was protecting a reserve. The first group also had 45 correct donation predictions. The second had two. The same rules apply to all 406 menus. For 15 of the 26, another reason could support the record. For 11, none did. We know this from the earlier comparisons. Keep the previous files fixed and treat the next round as exploratory.

Does a more specific concern qualify the conclusion from a general goal? Consider a comparison only if a single reason, care or financial resilience, already leads. Leave all other results alone. Use only directions that Lean actually emitted in the prior tests, excluding the reversal. A remaining tie does not authorize a prediction.

## Eight competing assumptions

| Family | General goal | Competing reading of facts already in the program |
|---|---|---|
| Doubt | Care | A concern about this particular offer or an earlier reason to avoid uncertainty affects the decision. |
| Sector | Care | A general concern about the sector can also matter. This reading is broader. |
| Focus | Care | A prior focus on another cause can compete for the same payment. The budgets may be separate. |
| Channel | Care | A practice of helping another way or a question about a separate channel might displace this transfer. |
| History | Care | An earlier contribution might satisfy the goal. It might instead be a habit that continues. |
| Check | Care | A possible check of the claim could delay help. A general verification practice need not be a condition here. |
| Size | Reserve | A partial payment could ease a constraint. This requires an extra assumption about affordability. |
| Method | Reserve | A concrete inquiry and a supplied payment method or opportunity to pay part could matter despite the constraint. |

Give each family one of three roles across the entire cohort. Omit it, admit it at the same level as the original reason, or let it take precedence. Resolve all leading reasons together and retain opposing directions. Try all 6,561 assignments. Use the full result of the earlier trial as the reference and compare separate records only after freezing the new predictions. Check every intervention under alternative order, missing evidence and renaming. Conditions already present in the same reason pool cannot create a new reason. Test this claim.

Report the single-family results, tradeoffs and whether any assignment improves matches without losing a previous match or introducing any new mismatch. Compare membership of changed cases as well as counts. An assignment which withdrew a match cannot count as preserving it. Correcting an error and introducing a different one cannot count as a clean improvement. Never use the envelope of best retrospective results as a fresh evaluation.

## Comparison criteria fixed before running these assignments

Use one role for each family across all programs. For each case, Lean tests every combination of the families actually present. The role of a missing family has no effect. Expand those local runs into a comparison for every global assignment. For each attainable combination of matches and mismatches, show how many assignments produce it. For compact reporting use the assignment with the fewest active families and then lexicographic order. Keep the tradeoffs for which no other assignment matches more without making more errors or makes fewer errors without losing matches. Also inspect every assignment that preserves every earlier study match without introducing a new mismatch. For this group report the most matches, then the fewest errors, then the fewest active assumptions and the same ordering. These descriptions use known results and carry no claim about future performance.

## Results

The eligible families can affect 43 comparisons. They include 15 errors and 28 matches. The remaining 363 programs keep the same survivors. Lean tested 654 distinct local assignments across the 406 programs. An absent family cannot affect a local outcome. The [global table](assignments.psv) expands these local comparisons over all 6,561 assignments. Its eight digits follow the order above. A 0 omits that family, a 1 admits it at the same level and a 2 puts it first. No data in these codes identify the case or the action.

| Priority change | Match | Mismatch | Undecided | Newly corrected | Matches reversed | Matches withdrawn |
|---|---:|---:|---:|---:|---:|---:|
| No change, 00000000 | 162 | 26 | 172 | 0 | 0 | 0 |
| Give size priority, 00000020 | 164 | 24 | 172 | 3 | 1 | 0 |
| Prioritize doubt and size, admit sector equally, 21000020 | 163 | 23 | 174 | 6 | 4 | 1 |
| Correct all 15 reachable errors, 00222220 | 149 | 39 | 172 | 15 | 28 | 0 |
| Minimize errors by allowing more ties, 00111110 | 134 | 11 | 215 | 0 | 0 | 28 |

Only the unchanged policy retained all 162 study matches. The apparent gain from a possible smaller gift is conditional. It corrects PFG-2244, PFG-17466 and PFG-18872 while reversing PFG-2501. In PFG-2501, offering part of the payment is compatible with the person's first stated willingness to give, but the donation field was zero. PFG-18872 had no clear first position. Keep the scoring target unchanged.

[Challenge.lean](Challenge.lean) constructs the local trials. The [driver](challenge.py) seals [the predictions](challenge-forward.jsonl.gz) before [scoring](challenge-scores.jsonl.gz). The [summary](challenge.json) includes all individual interventions, assignment counts for each outcome and the tradeoffs. The study uses the same subjects and hypotheses. No assignment created a new direction for any of the 95 unsupported records. All are development results.
