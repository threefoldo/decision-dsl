# functional-v0.1 pilot 02: general-v2 on conversations it was not built from

Written 2026-09-28, before any conversation was sent to a subagent. No outcome is read at any point.

## Why

`general-v2` was built from pilot 01's gaps and approved by Norman. On pilot 01's own conversations it reached an
option in 20 of 20, with 9 single predictions. That is not a fair test of rules written from those same
conversations. Pilot 02 runs the released `general-v2`, unchanged, on 20 conversations that nobody has read. It also
fixes the two measurement problems pilot 01 found.

## Changes from pilot 01

1. **Step 3 is done without the library, enforced.** Each batch uses two subagents. Phase 1 gets only
   `PHASE1.md` and the conversations, and writes the evidence and functions. Phase 2 is a different subagent. It gets
   `PHASE2.md` (which includes the library), the conversations and the phase-1 records, and writes the facts,
   targets and gaps. It may not change the evidence or functions, and `pipeline.py` checks this. `PHASE1.md`
   contains no rule or predicate.
2. **Rules that rule an option out are counted.** The runtime now reports `eliminations`: how each ruled-out
   option was ruled out. The summary lists rules found in chains to a choice and rules found in eliminations
   separately, and reports "rules used nowhere" only when a rule appears in neither.

## Method

- **Conversations:** 20, drawn with `random.Random(20260929)` from process test 03's test set, excluding every
  conversation read before (test 03's 160, general-v1's 3, pilot 01's 20). Script: `choose_conversations.py`; list:
  `data/ids.json`.
- **Library:** `general-v2`, as released; nothing is changed during the pilot.
- `pipeline.py general-v2` merges the phases, checks the records (pilot 01's checks, plus the phase boundary),
  assembles the programs, runs them and summarizes them.

## Measures, and what pilot 01 on v2 gives for comparison

| Measure | pilot 01 on v2 (built from those conversations) |
|---|---|
| reach any option | 20 of 20 |
| a single prediction | 9 of 20 |
| statements of the choice reproduced | 19 of 22 |
| gaps per conversation | 1.55 |

## Expected before running

- Fewer conversations reach an option, and more gaps appear per conversation, than on pilot 01, because the rules
  were not written from these conversations.
- "A small amount is enough" will again leave *all* and *a little* tied, where a reason exists and no limit is
  stated.

## Results (2026-09-28; no outcome read)

`pipeline.py general-v2` → `data/general-v2/`. All 20 records pass every check, including the phase boundary: no
phase-2 record added or changed evidence or functions.

| Measure | pilot 01 on v2 (built from those conversations) | **pilot 02 on v2 (unseen)** |
|---|---|---|
| reach any option | 20 of 20 | **16 of 20** |
| reach an option with no hypothesis assumed | — | **8 of 20** |
| a single prediction | 9 | **6** (4 donate a little, 2 give nothing) |
| statements of the choice reproduced by some chain | 19 of 22 | 20 of 22 |
| gaps per conversation | 1.55 | **3.05** (47 predicate, 14 rule) |

Both expectations held: fewer conversations reach an option, and gaps per conversation doubled. The library carries
the conversations it was written from better than new ones.

**Why 14 conversations get no single prediction:**
- **10 tie between *all* and *a little*** (6281, 11607, 13762, 16790, 17140, 18186, 18621, 18764, 19016, 20832).
  A reason exists (past giving, a valued goal, a request), and nothing says how much. That is the largest single
  cause again.
- **4 reach no option** (15475, 17655, 17738, 20630):
  - 15475 and 17655 never state a choice, and no amount is requested;
  - 17738 and 20630 name amounts through the persuader's figure or a matching offer, which no predicate carries.
- 20832 has the roles reversed: the charity and the $2 never come up. It is counted among the ties, but it is not a
  test of the library.

**Where a prediction disagrees with the person's statement:** 18642 is predicted *donate a little*, but says "I'll
give the full $2". The phase-2 subagent wrote `needed-for` as a hypothesis from "what I can when I can without
breaking my bank" (turn 20). Its notes say this conflicts with the stated amount at turn 10.

**Rules:**
- Rules that ruled an option out are now counted: `cannot-pay` 8, `only-the-spare-part` 4,
  `moved-outside-the-setting` 4, `doubted-options-are-ruled-out` 2, `nothing-to-spare` 2, `essentials-first` 2.
- Used nowhere: `large-part-is-not-free`, `already-covered`, `no-reason-to-pay`, `reason-from-a-peer`, `keeping-it`.

**Recurring gaps in phase 2, the input to the next library round:**
- *all* against *a little* with no limit stated;
- trust in the charity, the positive counterpart of `doubts-effect` (16790, 17322, 17738, 18621, 18764, 19016);
- requests and agreements that name no amount;
- the persuader's own amount, or a matching offer, as a reference (8094, 17655, 17738, 20630);
- feelings toward the people helped (3731, 6281).

## Phase 2 redone on general-v3 (2026-09-28; no outcome read)

`general-v3` (F–J) was released. Phase 1 was reused unchanged, because it never saw a library. New subagents wrote
phase 2 with `PHASE2-general-v3.md`, and `pipeline.py general-v3 phase2-general-v3` was run. These conversations
contributed to v3's gaps, so this is not an unseen test; pilot 03 is.

| Measure | v2 | v3 |
|---|---|---|
| reach any option | 16 | **20** |
| reach an option with no hypothesis assumed | 8 | **14** |
| a single prediction | 6 | 7 |
| statements of the choice reproduced | 20 of 22 | 26 of 28, including 6 of 6 "donate, amount not stated" |
| gaps | 61 | **41** |
| records with a problem | 0 | 2 |

**The 2 problems:** in 18621 and 20630, the function that *is* the stated amount got neither facts nor a gap. The
check should count a function carried by a target as covered. This is recorded, not repaired.

**Where the prediction changed:**
- **18621:** tie → donate a little. `partly-committed` (J): "I do donate to charity already, so I'm not sure how
  much I can afford". It matches "I will donate .50".
- **19016:** tie → donate a little. `larger-not-needed` (F): "0.30 cents is adequate". It matches her amount.
- **15125, 18642:** donate a little → tie. More reasons now reach both sizes.
- **17655:** no chain → **donate a little, against her statement** "I wasn't planning on making a donation. I was
  hoping to use it for my household". Her chains come from what the *persuader* did: the offer to match (I) and the
  open request (H). Her refusal is a target, which no rule may read. "Use it for my household" was written only as a
  hypothesis `needed-for`, which leaves a small part free.

  **A design issue for Norman:** rules E, H and I derive reasons from the other party's actions. When a person
  refuses without a reason the rules can read, being asked is enough to reach donating. The subagent's choice of
  facts mattered: `keeps` or `none-to-spare` would have blocked it. But the library allows the persuader's actions
  to outweigh a refusal it cannot see.
