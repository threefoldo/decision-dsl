# Revisit every failed comparison · development study 1

[Results and case browser](https://ratchet.reasonrig.com/projects/decision-dsl/p/repair.html) · [Case 15830](https://ratchet.reasonrig.com/projects/decision-dsl/p/case-pfg-15830.html#attempts) · [Original study](../verification-v1/README.md) · [Order of experiments](PLAN.md) · [Case register](cases.psv) · [Policy results](comparisons.psv)

## What improved

We revisited all 282 original failures, including 39 mismatches, 14 conflicts and 229 cases without a direction. We also replayed the 78 matches and the 46 programs with no reported choice. Each of the 360 scored programs kept its original action meanings and target. In donations the primary target is the recorded donation. The first clear chat position is a second comparison.

| Same 360 choices | Match | Mismatch | No direction | Conflicting reasons |
|---|---:|---:|---:|---:|
| Original CaseTrace | 78 | 39 | 229 | 14 |
| Study policy `bounded` | 162 | 26 | 163 | 9 |

The study policy recovered 85 choices, with 13 corrections and 72 decisions from ties. It preserved 77 earlier matches. E06 became undecided when the revised risk comparison was unknown. No former match or tie became a new mismatch. The policy still failed to pick the recorded option in 198 comparisons.

**Why use this policy?** It kept the original target, preserved uncertainty about missing routes, corrected mismatches and avoided new errors on these cases. It was selected retrospectively after earlier results were known. Other rules made different tradeoffs. Prioritizing a possible small gift (`partialFirst`) yields 169 matches and 25 errors, including one reversed earlier match and one new error on a former tie. A more permissive policy (`wider`) gives 182 matches and 35 errors, reversing two earlier matches and making 11 errors on former ties. An offer to give part of the payment leaves the person's ability to afford it uncertain.

These are development comparisons by one retrospective reader. They demonstrate conditional fit. The actor's motive can remain unknown. Neither the production library nor any earlier study was changed. The choices have been seen and cannot be used as fresh evaluation data.

## What the inputs contain

Use the original source and action key linked in [cases.psv](cases.psv). The original evidence windows, counterbalancing and case boundaries come from [programs.py](../verification-v1/programs.py). Keep the first disclosure and any later outcomes apart from earlier facts. Earlier circumstances described in retrospect are eligible only as descriptions of an existing condition or expectation. The first account of a choice can include the event itself. This limits claims about forecasting.

Replay uses existing codes and runs without a model. One reader inspected the local sources for additional structured observations. The review was informed by earlier errors. These additional codes require independent checking. Source hashes and references verify identity and timing. Interpretation still requires judgment. This study did not access a new reserve or train weights.

| Supplemental observation | Source |
|---|---|
| Recipient clues and fundraiser statements, each with a speaker-specific utterance ID | [dialogues.psv](dialogues.psv) |
| Whether the first offer mentioned a portion of the payment | [offers.psv](offers.psv) |
| Timing and status of an investigation in all 14 earlier check cases | [checks.psv](checks.psv) |
| 64 questions or concerns and their exchanges, coded as statements whose accuracy remains unknown | [exchanges.psv](exchanges.psv) |
| Last method inquiry previously coded in each of 39 dialogues and its immediate reply | [inquiries.psv](inquiries.psv) |
| One comparable feature, input revisions, evidence locations and limitations for 159 accounts | [accounts.psv](accounts.psv) |
| 55 further circumstances, three rating menus and 50 additional direct comparisons | [changes.psv](changes.psv), [ratings.psv](ratings.psv), [contrasts.psv](contrasts.psv) |
| 49 possible personal and wider social connections | [connections.psv](connections.psv) |

A dash in a patch column means no change. A question mark in a route patch suppresses the assumed route list. Unknown and possible features cannot defeat a rival. Expected means an attributed expectation. Presence and absence refer to the same property for both plans. A feature can be present regardless of what the person prefers. In a public program the field `replyType` is the fundraiser response category. Earlier programs contain no score key. Descriptions, limits and [questions still to investigate](questions.psv) stay outside the rules. The 13 new account observations marked atGoal, atAvoid or atFear enter only the disclosure audit.

## What Lean did

1. [Run.lean](Run.lean) compares four actual [CaseTrace](../../../../pages/CaseTrace.lean) projections from the original and revised evidence crossed with original and revised routes. Removing locator-only differences leaves 68 fact changes and 26 route changes in 87 distinct programs. Test the existing Abduction, Standards, Priority and missing-premise checks alongside the case comparison. Preserve opposing directions. The artificial reversal of a practice is a negative control.
2. [Refine.lean](Refine.lean) tests changed circumstances, repeated friction, commitments, requests, risk, rating endpoints, participation history and small-gift opportunities. The same feature is tested on both plans. The opposite event preference receives no score.
3. [Scope.lean](Scope.lean) separates a current investigation, a general practice and an explicit prerequisite. It also tests the earlier exchange, costs, deadlines, continuity and new methods. [Focus.lean](Focus.lean) distinguishes a method question from a request for evidence of impact. It tests weak signals, missing confirmation and alternatives to giving. The `opportunity` comparison adds direct account contrasts to the narrower donor policy.
4. [Bridge.lean](Bridge.lean) returns to CaseTrace with the reconstruction's broader routes for donations, or with a possible relationship signal for other decisions. Tests include giving both actions a route to checking claims or to maintaining contact. The earlier care-withholding policy is also reproduced.
5. [Sweep.lean](Sweep.lean) tries each emitted reason name as the sole leader. When a promoted name is absent the fixed reference is `opportunity`. Duplicate paths do not add votes. A name with opposite directions preserves both. Every pair of present names is tried together. The first sweep checked 3,233 pairs. The enlarged comparison checked 3,669, of which 3,655 had a record. The `oneLeader` and `exhausted` theorems prove that any nonempty group with just one direction already has an individual name with that direction. A missing fact or a new principle could change the pool.
6. [Bounded.lean](Bounded.lean) tries nine final selection and abstention policies without adding a direction. In `bounded`, a personal check or close relationship may fill an empty result only when the revised routes are known. A practice alone does not outrank an opposing bond. Earlier stages determine whether a recent obstacle, a planned investigation or a more specific context takes precedence. See the full sequence in [PLAN.md](PLAN.md).
7. Python assembles and validates typed inputs. Lean selects survivors. Only after byte-checking the full forward archive does the scorer receive the record. The original and opposite answers share exactly the same predictions. Missing answers never enter this scoring call. Every stage tests alternative order, renamed keys and removal of evidence. The independent program replay also checks unknown routes on either side, equal options, withheld locators and eight individual removals.

For PFG-15830 the original need clue favors giving. Turn 15849 also indicates a plan to research this charity. Adding that clue and a screening route for waiting leaves two opposing reasons. Giving the current investigation priority selects keeping. Removing timing changes the result to giving. The lack of time was described only at disclosure. A general research habit in PFG-18784 gets different treatment. The assumption that a planned check postpones a decision remains contestable.

## How far the attempts reached

Of the 282 original failures, 85 matched under the fixed policy and 102 more could match under another interpretation or priority. Choosing a separate winning assumption after reading each record would be circular. The remaining 95 include 68 without a distinguishing reason and 27 with only a rival direction. PFG-3936 matches only by inverting a practice. The control earns no credit. No final combination, tied pair or deletion supplied a previously unavailable fit.

There are 175 distinct expanded donation inputs when references are masked and menu type is preserved. Fifteen groups contain both decisions, covering 81 cases. At least 30 must remain wrong or open under any deterministic rule using only those same fields. Sixty of the 95 unsupported comparisons are in these groups. The number 30 is the sum of the smaller action counts in the mixed groups.

Of the 85 unsupported donations, 15 have no earlier recipient turn. A separate unscored [disclosure check](timing.py) finds a new direction for the recorded donation in 18 when the first reply is included. Ten of those have only that direction. Of the 161 clear first chat positions, 33 differ from the recorded field. Keep this discrepancy visible. The chat comparison gives 43 matches, 18 mismatches and 100 undecided under the same study policy.

## Final test of the 26 remaining mismatches

All were donations. In 23 cases a care goal favored giving when the person kept the payment. In three, concern for a reserve favored keeping when the person gave. An alternative reason could distinguish the recorded action in 15. In the other 11 only the rival had support. The 172 ties include 163 with no direction and nine with opposing reasons.

We ran [one additional experiment](CHALLENGE.md) across all programs. Eight possible concerns could be omitted, considered equally or prioritized. Of 6,561 assignments, none corrected an error while keeping every previous match. Prioritizing a smaller gift corrected three but reversed PFG-2501. All 15 reachable errors could be corrected together by reversing 28 previous matches. The [full results](assignments.psv) preserve those costs. No new claim about the person's intent follows from any of these changes.

## Replay

Run from the repository root with Python 3.10 or newer and the pinned Lean toolchain. No original corpus is required to reproduce the saved results.

```sh
study=lib/decision-principles/studies/repair-v1
(cd lib/decision-principles && lake build)
(cd "$study" && sha256sum --check --quiet replay.sha256)
python3 "$study/revisit.py"
python3 "$study/sensitivity.py"
python3 "$study/challenge.py"
python3 "$study/test_repair.py"
```

Export one complete input and change the scoring key without running the forecast again. The same JSON appears on each case page.

```sh
work=$(mktemp -d)
python3 "$study/revisit.py" --program PFG-15830 > "$work/input.json"
python3 "$study/sensitivity.py" --forward < "$work/input.json" > "$work/run.json"
cat "$work/run.json"
python3 "$study/sensitivity.py" --compare K < "$work/run.json"
python3 "$study/sensitivity.py" --compare G < "$work/run.json"
python3 "$study/revisit.py" --case PFG-15830
python3 "$study/revisit.py" --program PFG-2501 > "$work/other.json"
python3 "$study/challenge.py" --forward < "$work/other.json" > "$work/extra.json"
cat "$work/extra.json"
python3 "$study/challenge.py" --compare K < "$work/extra.json"
```

The independent [sensitivity driver](sensitivity.py) runs a program from standard input. Redundant fields describing the same option must agree. The cohort replay checks all fixed intermediate trials against the separate original run. `revisit.py --forward KEY` replays the full frozen cohort and exports one complete earlier trace without comparing answers. Add `--corpus ../paper-copilot/data/decision-corpus` to the cohort replay for the local source audit.

[programs.jsonl.gz](programs.jsonl.gz) and [forecasts.jsonl.gz](forecasts.jsonl.gz) precede [scores.jsonl.gz](scores.jsonl.gz), [timing.jsonl.gz](timing.jsonl.gz) and [review.jsonl.gz](review.jsonl.gz). [policies.json](policies.json) defines the order of the stored policies. The [summary](summary.json) includes domain results and matched-input groups. [Sensitivity results](sensitivity.json) are separate from scored strategies. Creation refuses to overwrite existing files. Use a new study directory for revised experiments.

## What would justify a library change

Recheck the source and required scope independently. Test the same event comparison across domains and the verification criterion on new donation cases. Compare failures, reversals, abstentions and inflated agreement from shared evidence on untouched groups. Use previously unseen choices to decide which assumptions deserve shared or domain status.
