---
name: decompose
version: 1.0
description: PLAN-phase skill. Map the open round's question onto the line's macro lattice — select the macro field(s) and claim id(s) this loop advances, choose the cheapest decisive probe/lever, and emit a schema-valid pre-registration. Generic; all domain content comes from the line spec passed as parameters.
---

# decompose — from a round question to a pre-registered probe

## Inputs (parameters; read, never assume)
- `LINE.md`, `macro_lattice.v<N>.md`, `gate_rules.v<N>.md` of the target line
- `execution/beliefs/`: current claims + verdict views + **negative-constraints view**
- The round's LOGBOOK entry (question, anchor, human checks — FIXED)
- The `tools/` manifest (what measurements are currently possible)
- Optionally: the ladder of levers already pre-registered by earlier loops

## Procedure
1. **Locate on the lattice.** Name the single macro (or lattice clause) this round advances (C1)
   and the specific field(s)/composition rule(s) the question touches. If the question does not map
   onto any macro, STOP and return a `lattice_gap` finding (candidate `meta`-round) — do not invent
   an off-lattice deliverable.
2. **Name the claims.** Existing claim ids advanced or contested; new claims as `status: candidate`
   (excluded from progress metrics until human-admitted). Check every one against the
   negative-constraints view: a REFUTED claim may be revisited only with a strictly stronger
   instrument + a stated new reason, recorded in the prereg.
3. **Choose the probe (MINIMIZE).** Enumerate candidate probes/levers reachable with current tools;
   pick the cheapest that is *decisive* for the named claims (would move a band either way). Prefer
   the pre-registered ladder's next rung over novelty.
4. **Pre-declare the outcomes.** For the chosen probe: what CONFIRM, REFUTE, and NULL/FLAT each
   mean for each named claim — all first-class. A probe with no refuting branch is not decisive;
   go back to 3.
5. **Emit the pre-registration** (`schemas/pre_registration.schema.json`): claims, probe, expected
   atom kinds, required nulls (delegated to `design_null`), decision rule, tool list, and the spec
   versions in force.

## Outputs
- `pre_registration.json` in the loop's run directory (schema-valid)
- A compact PLAN summary for the orchestrator's state ledger (≤10 lines)

## Checklist (answerable from outputs alone)
- [ ] Exactly one macro (or one lattice clause) named?
- [ ] Every touched claim id listed, candidates marked, negative-constraints cross-checked?
- [ ] REFUTE and NULL branches spelled out, first-class?
- [ ] Probe justified as cheapest-decisive (alternatives named)?
- [ ] Spec versions (`lattice_v`, `gate_rules_v`) recorded?
