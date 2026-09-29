# Review: candidates for general-v3

2026-09-28 · skill `decision-library-update`, step 3 · **nothing is released until Norman approves**

- Draft library: [draft-general-v3.dsl](draft-general-v3.dsl), which is general-v2 plus candidates F–K. No v2 rule is
  changed, so programs without the new predicates run exactly as on v2.
- Check: `check_library.py draft-general-v3` gives 0 errors and 1 warning (`puts-first` is still read by no rule).
  The same check found and fixed a bug in the checker itself: a `;` inside a string was being treated as a comment.
- Input: the gaps of the 40 conversations extracted on general-v2 (pilot 01's re-extraction and pilot 02). No outcome
  was read.
- Traces: [draft-general-v3-traces/](draft-general-v3-traces/). Each is a conversation's existing record, plus the
  new facts its words state, citing evidence items that already exist, run on v2 and on the draft.

## The candidates

| | Gap | Decisions | New person predicate | Rule (when → then) |
|---|---|---|---|---|
| **F** | a small amount is enough | 6: 4385, 6831; 3731, 13245, 18621, 19016 | `(small-is-enough person ?goal)` | larger-not-needed: the person believes a small amount achieves the goal, and there is a small option costing a part of what a larger one costs → the larger option is ruled out |
| **G** | trust that the option works | 6: 4385; 16790, 17322, 17738, 18764, 19016 | `(believes-effective person ?option)` | reason-from-trust → `has-reason` |
| **H** | a request that names no amount | 5: 8880, 9226, 19962; 15475, 16790 | `(asks-for-some ?who ?goal)` | reason-from-an-open-request → `has-reason` for any option serving the goal |
| **I** | an offer to match the gift | 4: 12522; 8094, 17655, 18642 | `(offers-to-match ?who)` | reason-from-a-match → `has-reason` |
| **J** | part of the resource committed elsewhere | 4: 17018; 6281, 17322, 18621 | `(committed-elsewhere person ?resource)` | partly-committed → `(not-free ?resource)`; a small part stays free |
| **K** | proof required, none given | 3: 5987, 18852; 15475 | `(requires-proof person ?option)` | unproven-options-are-ruled-out → `ruled-out` |

`elsewhere` examples:
- **F:** one coat of paint covers the wall, so the buyer skips a second can.
- **G:** a patient takes a treatment they believe works.
- **H:** a colleague asks for help moving without saying for how long.
- **I:** an employer matches retirement savings.
- **J:** a paycheck partly committed to a loan.
- **K:** a buyer finds no certificate for a part.

## Traces

| | Decision | The person's words (new fact) | v2 | draft v3 |
|---|---|---|---|---|
| F | 19016 | "but I think 0.30 cents is adequate…" | tie: all / a little | **donate a little**, matching "I am definitely making a donation … of 0.30 cents" |
| G | 18764 | "they are also very clear with their financial report which make me trust" | tie | tie, with more chains: a reason for both sizes |
| H | 16790 | persuader: "are you interested in donating?" | tie | tie, with more chains |
| I | 17655 | persuader: "If you donate an amount today I will match that donation." | **no chain** | chains to both sizes; the policy picks donate a little. She stated no choice, so there is no target |
| J | 18621 | "I do donate to charity already, so I'm not sure how much I can afford" | tie | **donate a little**, matching "I will donate .50" |
| K | 18852 | "i dont feel comfortable donating unless i see more documentation" | give nothing (via D) | give nothing, with parallel chains through K and D |

## What the traces show

1. **F and J separate the size of a gift.** They are the first rules since A to do so, and they address the largest
   remaining cause of ties: 10 of the 14 unpredicted conversations in pilot 02.
2. **G, H and I add reasons.** They let conversations reach an option (17655), but a reason reaches every option
   serving the goal, so they do not settle size. They are worth having because the reasons they carry are real,
   but they do not reduce ties.
3. **K overlaps D.** "No proof, so no" and "doubts it works" rule out the same options. One alternative to a new
   rule is to change the extraction instructions, so that `doubts-effect` is written when the person demands proof
   and none is given. That keeps the library smaller.

## What changes on the 40 existing programs, facts unchanged

Nothing. No v2 rule is changed, and the old records cannot contain the new predicates. The effect appears only after
re-extraction.

## Not a library matter: agreeing without an amount

"Yes, I would be happy to donate" (16790, 18764, 13762) is a statement of choice, but a target must name one of
the three options. Allowing a target of *donate, amount not stated* is a change to the pipeline, not to the rules.

## Recorded, not candidates (fewer than 3 decisions)

- feelings toward the people helped: 3731 guilt, 6281 sadness. 17655 only acknowledges suffering;
- the persuader's own gift as a model, without "same situation": 8880, 19330, 20630. This would loosen the v2
  rule `reason-from-a-peer`;
- an amount that rises with repeated asks (6281); a fixed share (17322); a windfall (16790); impatience (8094);
  someone else being responsible (17655); a conditional limit (18642).

## To decide

1. Approve, change or reject F–K. My recommendation: approve F and J; approve G, H and I as reasons; for K, write
   `doubts-effect` instead of adding a rule.
2. Whether to allow a target with no amount.
3. After release: re-extract pilot 02 with the two-phase instructions, and report its effect as step 5 of the skill
   says. Then test on fresh conversations: the rules have now seen pilot 02 too.
