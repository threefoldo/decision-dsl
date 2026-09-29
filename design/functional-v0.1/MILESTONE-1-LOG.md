# Milestone 1 · log

## Round 1: pilots 04 and 05 on general-v5 (2026-09-28)

| | pilot 04 | pilot 05 |
|---|---|---|
| 1. records pass every check | **no**: 14433 has two facts tied to no phase-1 function | yes |
| 2. statements explained (≥ 90%) | 15/18 = 83%, **no** | 13/15 = 87%, **no** |
| 3. explained by a chain assuming no hypothesis (≥ 75%) | 12/15, yes | 10/13, yes |
| gaps per conversation | 3.30 | 1.70 |

**The five unexplained statements:**

| Decision | Statement | Why no chain agrees | Fix |
|---|---|---|---|
| 04-9730 | give nothing ("I wish I could give money") | `(none-to-spare person money)`, but nothing ties the task payment to the person's money | world fact `(part-of task-pay money)`; rule `withheld-reaches-parts`: withholding a whole withholds each part, however deep |
| 05-6898 | give nothing | "barely able to pay for my own rent" was written as `needed-for`, which leaves a small part free | phase-2 guidance: having nothing to spare ("barely able to pay rent", "can't afford anything") is `none-to-spare` |
| 05-13392 | give nothing ("right now I can't") | the deferral was written for donate-all only, though the words cover any donation | phase-2 guidance: a deferral or refusal covers every option the words cover |
| 04-11974 | donate ("I am happy to help") | only interest and approval were recorded, and no rule reads them | rule `reason-from-interest` |
| 04-18392 | donate a little | the same: the only reasons are interest and approval | the same rule |

The check failure in 14433: phase 2 wrote facts for evidence no phase-1 function cites. Phase-2 guidance now says:
never write a fact without a phase-1 function; note the missed item instead.

Pilots 04 and 05 shaped these fixes, so they no longer count. Round 2 uses two new pilots, 06 and 07.

**Criterion 4 for round 1** (gaps raised in 3 or more conversations of pilots 04 and 05):

| Gap group | Decision |
|---|---|
| interest in helping, which no rule read | adopted: `reason-from-interest` (S) |
| money in general, not tied to the task payment | adopted: world fact `(part-of task-pay money)` and `withheld-reaches-parts` (T) |
| nothing to spare written as a need that leaves a small part free | extraction guidance, not a rule: `none-to-spare` |
| approval of the charity, which no rule reads (7124, 8696, 11974, 18392) | **rejected as a reason:** approving of a recipient without committing is not a reason to give (the vocabulary was added in v5 for this reason). It stays a fact no rule reads |
| considering an amount, which no rule reads (6898, 8696, 11974) | **rejected as a reason:** considering is not yet a reason. It stays a fact (Norman on 17221: "facts and preferences, not related with rules or choices") |
| `puts-first`, still read by no rule (6898, and earlier 12036, 14535, 18621) | **rejected as its own rule:** its uses differ (one's own needs, one's own country, local causes), and each is carried by a more precise predicate, `none-to-spare` or `requires` |

## Round 2: pilots 06 and 07 on general-v6 (2026-09-28)

| | pilot 06 | pilot 07 |
|---|---|---|
| 1. records pass every check | **no** (1: 14189) | **no** (4: 16626, 17201, 18352, 20123) |
| 2. statements explained (≥ 90%) | 13/14 = 93%, yes | 18/18 = 100%, yes |
| 3. explained by a chain assuming no hypothesis (≥ 75%) | 12/13 = 92%, yes | 15/18 = 83%, yes |
| gaps per conversation | 2.60 | 2.40, not rising |

Criteria 2, 3 and 5 are met on both pilots. **Criterion 1 fails on all five records for one reason:** a function had
neither facts nor a gap, and phase 2 explained why in its notes.
- In 14189 the end of the conversation settled the function (a doubt that was answered, so no doubt fact is written).
- In 16626, 17201, 18352 and 20123, "the task payment is the only source" is already stated by the task's fixed
  options.

The record had no field for either case, so the check could not count them. The check is not loosened after the
fact: round 2 is **not met**.
- **Fix for round 3:** a phase-2 field `carried: {function, by: "end-state" | "task", note}`, which the check counts as
  covered.
- **Criterion 4:**
  - adopted: `limited-means` (U), `reason-from-duty` (V), and the vocabulary `seldom-gives`, `rapport-with`,
    `holds-choice` (general-v7);
  - extraction guidance: identifying with those in need is `moved-by-need`;
  - rejected: someone else's claim that a small amount is enough (the claim is not the person's belief); questions as
    reasons;
  - rejected, but **flagged for Norman**: approval as a reason, raised in 8 or more conversations.

Round 3 uses two new pilots, 08 and 09, on general-v7.
