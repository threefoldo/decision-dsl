---
name: run_measurement
version: 1.0
description: WORK-phase skill. Execute a pre-registered probe by driving the line's tools (domain code) — never computing domain results itself — and translate tool outputs into schema-valid CANDIDATE evidence atoms with full provenance and recorded validity checks. The LLM orchestrates and formats; the tools compute; the floor decides admission later.
---

# run_measurement — tools compute, this skill orchestrates and records

## Inputs
- The loop's amended `pre_registration.json` (probe + nulls + validity checks + atom kinds)
- The line's `tools/` manifest; the run directory `execution/runs/<round>_<loop>/`
- Spec versions in force (`lattice_v`, `gate_rules_v`) and this skill's own `name@version`

## Procedure
1. **Positive control first.** If this loop introduced or changed any tool/skill combination, run
   the pre-registered planted-signal self-test and record its result as its own atom
   (`kind: positive_control`). A failed self-test BLOCKS the real run (return to PLAN with the
   failure — that is a finding, not an error to route around).
2. **Run the probe via tools.** Invoke exactly the tools named in the prereg with their recorded
   configs/seeds. All domain computation happens in the tools; if a needed computation has no tool,
   emit a `tool_gap` feedback entry and stop — do not compute it in-context.
3. **Run the null battery** the same way, same session, same configs (nulls are measurements too).
4. **Record validity checks.** For every atom, evaluate each pre-registered validity check from
   tool outputs alone and record `pass`/`fail` per check. Never omit a failed check; an atom with a
   missing validity record will (correctly) not be admitted.
5. **Format candidate atoms** (`schemas/evidence_atom.schema.json`): measurement, value(s), floors/
   nulls, op/cell identifiers, provenance block (skill@version, tools+configs, spec versions,
   round/loop), `adversarial_class` if this atom is a survived falsification attempt. Atoms are
   *candidates* in the run directory — appending to the ledger happens in the loop's CHECK, after
   the floor.
6. **Never** stamp a verdict, interpret a band, or edit anything outside the run directory.

## Outputs
- Artifacts + `atoms.candidate.jsonl` in the run directory
- A compact WORK summary (what ran, what failed, anomalies) for the state ledger

## Checklist
- [ ] Positive control run (or explicitly not required: no instrument change this loop)?
- [ ] Every atom schema-valid with a COMPLETE validity record (failures included)?
- [ ] Provenance block complete: skill@version, tools+configs+seeds, lattice_v, gate_rules_v?
- [ ] Nulls measured under the same conditions as the probe?
- [ ] Zero domain numbers produced outside a tool?
