# Review: candidates for general-v2

2026-09-28 · skill `decision-library-update`, step 3 · **nothing is released until Norman approves**

- Draft library: [draft-general-v2.dsl](draft-general-v2.dsl), which is general-v1 plus candidates A–E. Every rule
  now has `(elsewhere ...)`.
- Check: `check_library.py draft-general-v2` gives 0 errors and 1 warning (`puts-first` is still read by no rule).
  The 18 conformance tests pass.
- Input: the gaps from functional-v0.1 pilot 01 (20 conversations; no outcome read).

## The candidates

One hand-traced program per candidate is in [draft-general-v2-traces/](draft-general-v2-traces/). Each one's facts
use only the person's words.

### A. Only a part is free · 3 decisions (12036, 15624, 18473)

"I can't afford more than 10 cents" · "I can probably only make a small donation" · "I have some spare money, albeit
its not much"

| New | |
|---|---|
| person predicate | `(spare-only person ?part)`: only this part of a larger resource is free |
| rule `only-the-spare-part` | when `(spare-only person ?p) (part-of ?p ?r)`, add `(not-free ?r)` |
| elsewhere | a diner with only twenty dollars to spare will not order a sixty-dollar meal |

Trace, 18473: only-the-spare-part makes task-pay not free, so cannot-pay rules out donate-all. Then
reason-from-a-valued-goal → affordable-if-free → take-an-affordable-option-with-a-reason gives **donate a little**.
There is one prediction, and it matches "I could go up to a dollar". This is the first rule that separates the size
of a gift.

### B. None to spare, or keeping it · 3 decisions (12274, 14535, 17383)

"I don't have any to spare right now" · "I would like to keep my earnings" · "I would rather keep my full task payment"

| New | |
|---|---|
| person predicates | `(none-to-spare person ?r)`, `(keeps person ?r)` |
| derived | `(withheld ?r)` |
| rules | `nothing-to-spare`, `keeping-it` (either one adds `withheld`); `withheld-is-not-free`; `withheld-parts-too`, which makes no part of it free, however small |
| elsewhere | a collector who prefers to keep a painting withholds it from sale, whatever the offer |

Trace, 14535: if "I don't have any to spare" refers to the task payment, then nothing-to-spare → withheld →
cannot-pay (both donate options) → the-only-option-left gives **give nothing**. If it refers to household money
(marked as a hypothesis), the person's valued goal reaches both donate options. The case turns on that reading, and
the output says so.

### C. Past giving as a reason to give again · 7 decisions (6831, 9226, 10246, 12522, 17018, 19330, 19962)

"i donate that charity … yes i donated" · "I also take in children" · "I have donated christmas gifts to local Toys
for Tots every year" · "just i am donate $100 dollar only" (one year back)

| Change | |
|---|---|
| person predicates | `(has-given-to person ?k)`, for one or more past gifts; `(says-covered person ?k)`, when the person says their giving already covers this |
| derived | `(gave-before ?k)` |
| rules | `a-past-gift-is-giving-before`, `regular-giving-is-giving-before`, `reason-from-giving-before` (unless the need is met) |
| **changed** | `already-covered` now also needs `(says-covered person ?k)`. In v1 it read any regular giving as "need already met". That was the one-way rule. |
| elsewhere | someone who has volunteered at a food bank has a reason to sign up for its next drive |

Trace, 19962: the chains to give nothing are gone. Past giving gives a reason, and it reaches **both** donate
options, so they tie. The size of the gift is still not separated here, because the person states no limit.

### D. Doubt that the option does what it is for · 4 decisions (5987, 8880, 14149, 18852)

"i am concerned proceeds would not be going to the appropriate place" · "I'm always concerned that the money doesn't
actually get to where it is needed" · "I'm not willing to give to organizations that have top heavy costs"

| New | |
|---|---|
| person predicate | `(doubts-effect person ?option)`, written as the end-of-conversation state: a doubt that was answered is not written |
| rule `doubted-options-are-ruled-out` | add `(ruled-out ?o)` |
| elsewhere | a patient who doubts a treatment works turns it down |

Trace, 18852: both donate options are ruled out, and the-only-option-left gives **give nothing**, matching "for
today, it would be $0".

### E. The current request as a reason · 6 decisions (12274, 14149, 15624, 17018, 18473, 19962)

Persuader: "Even a small donation right now would help so much!", then the person says "I'll donate 10 cents".

| New | |
|---|---|
| person predicate | `(asks-for ?p ?option)`: the request **currently** standing, not every ask made |
| rule `reason-from-a-request` | add `(has-reason ?o)` |
| elsewhere | a neighbour asked to water plants for a week has a reason to agree |

Trace, 12274, with the end state: the early "I would rather keep my full task payment" was withdrawn when the
person gave 10 cents. The request gives a reason for donate-a-little, and the prediction is **donate a little**.

**Open question for E:** "currently standing" is an extraction judgment. The persuader in 18473 asked for $2 and
then accepted $1. If both asks were written as facts, E would give reasons to both sizes. Writing only the last ask
settles it, but that puts a judgment of timing into the facts.

## What changes on the 20 pilot programs, facts unchanged

Only C's change to `already-covered` can affect them; A, B, D and E need predicates the old records do not have.

| Decision | v1 | draft v2 | Justified by the words? |
|---|---|---|---|
| 19962 | give nothing (4 chains) | donate: all or a little (tie) | **yes**: "i donate that charity … i will like to donate 50$" |
| 9226 | ties, including give nothing (4 chains) | donate: all or a little | **yes**: she takes in children, and gives half her earnings |
| 8880 | give nothing, which reproduced the target | donate: all or a little | **no**: "I have my preferred charities and they are not on my list". Her decline rested on the one-way rule. What she states is a closed list of charities (a gap only she raised) and doubt about overhead (D). Re-extraction with D may restore give nothing. |

## Recorded, not candidates (fewer than 3 decisions)

- a small amount is enough (4385, 6831): this would separate sizes for people who state no limit;
- another charity first (4650); a closed list of preferred charities (8880);
- sharing a role with those helped (6919); matching another's gift (12522);
- spreading gifts across causes (17018); own country first (12036).
- `puts-first` is still read by no rule. B covers the three decisions that used it for family or keeping earnings,
  and its own-country use has only one decision.

## To decide

1. Approve, change or reject each of A–E. For E, decide how "the current request" is written.
2. After release: re-extract the decisions whose gaps named a new predicate (every A–E decision above, and 8880),
   then report the effect separately from the unchanged programs, as step 5 of the skill says.
