---
name: synthesize
version: 1.0
description: Terminus skill. Write the loop/round result document FROM THE LEDGER AND ARTIFACTS — never from conversational memory — after the verify pass. Separates measured atoms from interpretation, states every branch outcome first-class, and prepares exactly what the human needs at /polya-debrief.
---

# synthesize — the result doc is a view over the ledger

## Inputs
- `execution/beliefs/` AFTER the loop's CHECK (verdicts.md regenerated, gate_state.json)
- The loop chain's pre-registrations, run artifacts, `verify_report.md`s
- The round's LOGBOOK entry (question, anchor, checks)

## Procedure
1. **Anchor on the checks.** Structure the doc around the round's human checks: for each, the
   named claim ids, their CURRENT bands (quote `verdicts.md`, do not re-derive), and the atoms
   that moved them.
2. **Separate the registers.** (a) *Measured*: atoms, values, floors — with artifact paths;
   (b) *Adjudicated*: bands, flags — quoted from the views; (c) *Interpretation*: clearly marked,
   never numeric-load-bearing. A reader must be able to strip (c) and lose no evidence.
3. **First-class negatives.** REFUTED / NULL / UNRESOLVED outcomes get the same prominence as
   confirmations, with their pre-registered meaning attached ("this was branch B of the prereg").
   An UNRESOLVED from a saturated null names the instrument boundary, not a failure.
4. **Honest scope.** Carry every scope caveat from `verify` (`WEAKENED` scopes, readouts tried,
   power limits) into the conclusion sentence itself, not a footnote.
5. **Debrief package.** End with: candidate claims awaiting adjudication · proposed merges ·
   STALE flags · feedback entries by disposition · the negative-constraints view delta ·
   open levers (the unfinished ladder).
6. Write to `<line>/docs/<date>_<round>_<slug>.md`; never touch LOGBOOK (the human's surface) or
   `meta/`.

## Checklist
- [ ] Every number traceable to an atom/artifact path; zero numbers from memory?
- [ ] Bands quoted from verdicts.md, not re-derived?
- [ ] Each human check addressed by name, satisfied-or-not stated either way?
- [ ] Negatives carry their pre-registered first-class meaning?
- [ ] Debrief package complete (candidates, merges, STALE, feedback, levers)?
