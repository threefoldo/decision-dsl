---
name: verify
version: 1.0
description: Adversarial verification skill, run before any terminus (and on demand). Independently attempt to REFUTE a loop's candidate conclusion — alternative explanations, leakage, null saturation, readout-dependence, power — using only the recorded artifacts and ledger, never the authoring context. A conclusion that has not survived this pass is inventory, not progress.
---

# verify — try to kill the result before the human sees it

## Inputs
- The loop's `pre_registration.json`, run artifacts, `atoms.candidate.jsonl`
- The line's `gate_rules.v<N>.md` and current verdict views
- CRITICALLY: run in a FRESH context (subagent) that did not author the work

## Procedure — the standing refutation battery
For the candidate conclusion, attempt each applicable kill:
1. **Leakage** — could the signal reach the measurement by a path other than the claimed one
   (duplicated units across splits, target in the features, contaminated eval)?
2. **Null adequacy** — is the null reachable and unsaturated? Would a stronger/matched null
   (random-subspace, matched-capacity, multi-draw) absorb the effect? Check the recorded
   saturation guard, don't re-derive from memory.
3. **Specificity** — does the effect move ONLY what the claim says (on- vs off-target), or is it a
   generic/shared effect wearing the claim's name?
4. **Readout-dependence** — would a different admissible readout flip the sign of the conclusion?
   A negative is only as strong as the readouts tried; say which were.
5. **Power/N** — for any negative or "no difference": was the cell powered to see the effect?
   An underpowered negative is UNRESOLVED, not REFUTED.
6. **Numbers-vs-prose** — every number in the candidate write-up traceable to an artifact/atom;
   any label that contradicts its own printed value is a defect.
7. **Prereg drift** — did the decision rule applied match the pre-registered one? Post-hoc rule
   changes route to feedback, not into the conclusion.

## Verdict
Return one of: `SURVIVES` (with what was tried), `KILLED` (the refutation, with evidence),
`WEAKENED` (survives with a stated scope reduction), `UNRESOLVED` (a decisive check is not
runnable — name the missing instrument → feedback). If SURVIVES and the check involved a real
falsification attempt, mark the relevant atoms `adversarial_class` (this is what lifts a claim past
the V5 SUPPORTED-STRONG cap — so never grant it to a rubber-stamp pass).

## Outputs
- `verify_report.md` in the run directory: attempts, outcomes, the verdict, scope edits
- Feedback entries for any defect found (with C6 disposition)

## Checklist
- [ ] Run from a fresh context, on artifacts only?
- [ ] Each battery item attempted or explicitly N/A with reason?
- [ ] `adversarial_class` granted only for genuine survived attempts?
- [ ] Every kill/weaken tied to a concrete artifact, not an intuition?
