# Verifying the reasoning library · version 1

[Case 15830](https://ratchet.reasonrig.com/projects/decision-dsl/p/case-pfg-15830.html) · [All comparisons](https://ratchet.reasonrig.com/projects/decision-dsl/p/verification.html) · [Plan](PLAN.md) · [Mismatch register](review.psv) · [Lean trial and proofs](Trial.lean)

**What the test asks.** Given a coded situation and the available actions, can the existing rules recover the recorded choice? Keep the answer separate until the forward trace is fixed. A mismatch is evidence to investigate the decision, representation and rules. A unique match still leaves the person's motive uncertain.

## Check a case

1. Read the source and identify the actor, choice, time and rival. Distinguish named alternatives from assumptions. Keep information at disclosure and later outcomes separate from earlier evidence.
2. Present the complete program. Reuse the saved codes. For an uncoded source use [decision-translate](../../../../.claude/skills/decision-translate/SKILL.md) for factors only. Leave missing routes null. A proposed route is a possibility.
3. Run [CaseTrace](../../../../pages/CaseTrace.lean) with the program alone. Lean maps cues to possible ends, routes to the ends they can serve and supported signals to candidate motives. Each reason that uniquely selects an option supplies a direction. Keep both actions if no reason distinguishes them or directions disagree. This binary test assumes access to both.
4. Freeze the trace and join the recorded key by source. Lean uses [assess](../../DecisionPrinciples/Reconstruction.lean) on the frozen sets. A different answer must leave the forward trace unchanged. An unanswered question stays unscored.
5. Locate the earliest disputed step. Try a source correction with the same rules, then a rule change with the same program. Save both old and new results. Compare corrections, new errors, lost matches and ties. Version the next experiment separately.

### Replay the development check

Run from the repository root with Python 3.10 or later, Lake and the pinned Lean toolchain. The saved codes replay offline.

```sh
study=lib/decision-principles/studies/verification-v1
(cd lib/decision-principles && lake build && lake env lean studies/verification-v1/Trial.lean)
(cd "$study" && sha256sum --check --quiet replay.sha256)
python3 "$study/verify.py"
python3 "$study/donations.py"
python3 "$study/test_verification.py"
python3 "$study/verify.py" --case PFG-15830
python3 "$study/donations.py" --case PFG-18538
```

With the local originals, run `python3 "$study/verify.py" --corpus ../paper-copilot/data/decision-corpus`. The [source check](source_check.py) verifies donation fields, earlier recipient references and the locations in the register. Donation locations are utterance IDs. Scruples locations count sentences in the post body, split at newlines or whitespace after sentence punctuation. The other sources use the study's numbered author lines. A valid location cannot certify an interpretation.

### Try a new binary program

The commands first export an example. Substitute the program from a case page or a new translation and supply the corresponding answer separately. The first output contains the complete reasoning trace. The last output identifies it by its SHA-256 digest.

```sh
study=lib/decision-principles/studies/verification-v1
work=$(mktemp -d)
python3 "$study/verify.py" --program PFG-15830 > "$work/input.jsonl"
python3 "$study/engine.py" --forward < "$work/input.jsonl" > "$work/forecast.jsonl"
cat "$work/forecast.jsonl"
printf '%s\n' '{"source":"PFG-15830","observed":"K"}' > "$work/answers.jsonl"
python3 "$study/engine.py" --compare "$work/answers.jsonl" < "$work/forecast.jsonl"
```

Use a single JSON object or one object per line. Give each decision a unique source key. A missing key in the answer file produces a null score. A duplicate, unknown answer, unexpected field or changed forecast stops the comparison. The engine reruns the programs and checks their complete traces before opening the answers. Use [the full driver](../../../../pages/case_runs.py) for pressure, interaction and three-option tests. Use the original study drivers for other menu types.

## What the existing test recovered

The [input adapter](programs.py) uses the original coding functions on 247 eligible development donations, 57 transfer cases, ten additional priority cases, 43 narrative pilot comparisons and 49 narrative review comparisons. It applies the pilot eligibility correction. Timing controls and reserved groups are outside this cohort. For donations, G means a positive amount and K means zero. The first chat position has its own comparison. The other studies use the original counterbalanced action keys.

| Source | Unique match | Mismatch | Opposing reasons | No direction | Unscored |
|---|---:|---:|---:|---:|---:|
| PersuasionForGood | 47 | 33 | 6 | 161 | 0 |
| HappyDB | 4 | 0 | 1 | 15 | 0 |
| Scruples | 24 | 3 | 7 | 13 | 0 |
| Stack Exchange | 1 | 1 | 0 | 12 | 19 |
| Reddit SHP | 1 | 0 | 0 | 12 | 23 |
| Amazon | 1 | 2 | 0 | 16 | 4 |
| **All** | **78** | **39** | **14** | **229** | **46** |

[Forward traces](forecasts.jsonl) · [Separate comparisons](comparisons.jsonl) · [Counts by menu and dataset](summary.json)

The original coding could reflect knowledge of the answer. This is a retrospective check on one common comparison. Other study rules and explanations with later evidence have separate results. It gives no estimate for unseen cases. The [verifier](verify.py) checks the archived factors, every baseline trace and the published scores. Controls change key names and order, mask source references, remove evidence, equalize routes, hide either route list and flip recorded answers. No control counts as a choice.

## Why case 15830 matters

The recipient acknowledged hunger at turn 15837. The input contains `recipientNeed` and no stated aim. The two assumed routes are assistance and reserve. Lean suggests care and keeps only G. The reply at 15851 and the donation field both indicate K.

In [13782](https://ratchet.reasonrig.com/projects/decision-dsl/p/case-pfg-13782.html) the same coded input, apart from source references, led to a positive gift. With declining assumed possible, 19 people gave and 13 kept the payment on this pattern. Across donation cases, 11 of 14 patterns include both actions, covering 242 of 247 cases. Grouping preserves menu type, action meaning, order, evidence presence and all other fields. Lean checks that hiding locator values preserves the trace apart from the source name. The theorem `sameProgram` proves why a deterministic function of identical inputs cannot uniquely recover two different actions.

The later [reconstruction](../persuasion-reconstruction/README.md) captured a desire to research the organization at 15849. Keep that richer menu, rules and cutoff fixed. With the need cue alone Lean finds G, with the research clue alone K, with both either and with neither no direction. Lack of time to complete the check appears only at disclosure. Keep it out of an earlier forecast.

## Where a mismatch sends the review

The [39 entries](review.psv) are a single reader's provisional triage. Each has a source location, a disputed step and a test. These notes never enter Lean.

| Check first | Cases | Question to resolve |
|---|---:|---|
| Record | 4 | Did the forecast match the first position in chat while missing the separate donation field? |
| Input | 11 | Did the program lose a relevant fact or change the speaker, event, scope or available rival? |
| Unknown evidence | 13 | Would a conclusion require a fact available only at disclosure or still missing? |
| Domain rule | 8 | Could a small gift preserve the required reserve, or does a changed product still meet a preference? |
| General rule | 3 | Do the goal and its route concern the same beneficiary and expected effect? |

Of 161 clear initial chat positions, 33 differ from the donation field. The remaining 86 donation cases have no clear first position to score. The four record checks concern baseline mismatches where the same forecast matches the chat.

## Test a missing input while holding the rules fixed

In [PFG-18538](https://ratchet.reasonrig.com/projects/decision-dsl/p/case-pfg-18538.html#evidence-check), the recipient asked about the fundraiser's donations at turns 18547 and 18549. The fundraiser answered at 18548 and 18550. At 18549 the recipient said a small contribution was affordable. The original input recorded limited funds. Its forecast favored keeping the payment. The donation field records ten cents.

The [input check](donations.py) uses the existing donation reconstruction, with the same menu and rules in all four runs. Keep the reported budget constraint in every row. Vary only the room for a small gift and the exchange about prior gifts. Stop before turn 18551.

| Earlier clues retained | Reserve argument | Peer example | Combined | Compared with the donation |
|---|---|---|---|---|
| Neither | K | None | K | Mismatch |
| Room for a small gift | Blocked | None | None | No direction |
| Peer exchange | K | G | K and G | Opposing reasons |
| Both | Blocked | G | G | Unique match |

The peer rule assumes the recipient used the answer as a guide to participation. They might have been asking only about the amount. In [PFG-744](https://ratchet.reasonrig.com/projects/decision-dsl/p/case-pfg-744.html#evidence-check), the example favors giving and matches the initial reply, while the donation field is zero. In PFG-16830, adding the example reopens a match. In PFG-21 it creates a match.

This follow-up was chosen after examining earlier results. Seven of the 247 development cases have at least one of these codes before the cutoff. Only 18538 has both. The [four runs per case](earlier.jsonl) include digests of the complete inputs and Lean outputs and the detailed programs for the seven cases. The [separate scores](earlier-scores.jsonl) compare with the donation field. The complete earlier run reproduces the archived reconstruction on all 247 cases. It uses a broader menu and vocabulary than the common test, so the four-way comparison stays separate from that test.

## Test a change before adopting it

The candidate withholds the vote for care when another's need is the sole support. It preserves the hypothesis, stated goals, other supporting cues and other votes. [Trial.lean](Trial.lean) receives the original Lean predictions without the answer or dataset. The unrestricted calculation has to agree with CaseTrace on every run. The domain comparison applies the restriction only to donations, keeping the other original results. Both rows use the same 360 observations.

| Scope | Mismatch to match | Mismatch to open | Match to open | Conflict to match | Conflict to mismatch |
|---|---:|---:|---:|---:|---:|
| Donations only | 0 | 29 | 45 | 1 | 5 |
| All six datasets | 0 | 29 | 46 | 4 | 5 |

**Keep the existing library unchanged.** Lean proves in `noNewVote` and `noRepair` that removing this vote cannot turn an excluded action into a unique match. It can leave no direction or resolve opposing votes. In Saweiox a match disappears. In Saw5k19 two competing reasons become a match. In PFG-14433 they become a mismatch.

When testing a future change, compare both options under the same criterion. Keep a source correction separate from a proposed rule. Retain uncertainty where the source cannot decide. Test a proposed domain interpretation in its own study. For a general rule, seek the same inference on fresh groups in at least two datasets with independent source review, a rival and a counterexample. Follow the [library plan](../../../../design/knowledge-library-plan.md) before promotion.
