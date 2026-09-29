# functional-v0.2 pilot 02: the v9 layers on conversations nobody has read

Written 2026-09-29, before generation. No outcome is read.

- **Library:** `pfg-donation-v2`, which extends `giving-v2`, which extends `general-v9`; frozen.
- **Phase 2:** instructions from `instructions.py pfg-donation-v2`. They add pilot 01's two corrections: a met
  requirement is a belief, and distrust of a kind of recipient is `distrusts`.
- **Conversations:** 20, `random.Random(20261011)`, excluding everything read before.
- **Phase 1:** identical to all earlier pilots.
- **Run:** `pipeline.py run pfg-donation-v2`.
- **Expected:** statements explained ≥ 90%, and ≥ 75% of those without an uncertain reading (the Milestone 1 bars);
  every record passing every check.

## Results (2026-09-29; no outcome read)

| Bar (set before generation) | Result | Met? |
|---|---|---|
| every record passes every check | 16/20 | **no** |
| statements explained ≥ 90% | 18/19 = **95%** | yes |
| ≥ 75% of those without an uncertain reading | 17/18 = **94%** | yes |

Other counts:
- 131 derivations reduce to 111 distinct paths, and no path fails an approval.
- The records hold 10 approval statements.
- Facts by category: 64 event, 34 preference, 22 belief, 12 state, 10 habit.
- 6 facts carry an alternative reading and 21 are hypotheses.
- Gaps: 22 predicate, 15 rule.

**The four check failures:**
- Five facts, in 11953, 12167, 14596 and 14769, record the persuader's request (`asks-for`, `asks-for-some`) with
  `"function": null`. No phase-1 function covered the request, and phase 2 may not add one. Neither rule of the
  task (cite a function; don't change phase 1) says what to do with an event that no function covers. That is a gap
  in the instructions. It does not change the result: every explained case still has a chain without an uncited
  fact (12167: 1 of 2; 14596: 6 of 6; 14769: 4 of 5).
- In 14596, phase 1 lists evidence type `behaviour` neither as found nor as unknown.

**Unexplained: 11953.** The person approved of the charity, then said $0 twice ("I also need the money for gas";
"we are both here to make money"; "Maybe you are getting something if I donate"). The facts rule out `donate-all`
(gas is an essential), but nothing reaches give-nothing:
- the need for gas covers the whole payment, not the small part;
- no rule reads `takes-task-as paid-work` or `rejects person persuader` toward giving nothing.

**Explained only under a hypothesis: 18083.** The person said "I don't know if it would actually go to a
foundation", then agreed to $1. The $1 is explained only if that doubt is read as set aside by the end.

**No statement:** 19552 (no request was ever made).

**Recurring candidates for the library:** the pay as earnings (`takes-task-as`) and suspicion of the asker
(`rejects`) toward giving nothing. Both appear as gaps in 11953 and in the batch-1 notes (12167, 14596). A stopped
regular gift (18704) and a wage grievance (8302, 14596) are predicate gaps.
