---
name: design_null
version: 1.0
description: PLAN-phase skill. Construct the reachable nulls, floors, and controls that make a pre-registered probe ADMISSIBLE — the measurement's validity checks — sized so they can actually discriminate (power), with saturation guards. Generic; the null family is chosen from the probe's structure, not from the domain.
---

# design_null — make the measurement falsifiable before running it

A measurement without a reachable null is not evidence (P-GATE/V1). This skill turns a
pre-registered probe into probe + the validity checks the floor will grade.

## Inputs
- The loop's `pre_registration.json` (from `decompose`)
- `gate_rules.v<N>.md` (which validity checks the line's rules already expect per atom kind)
- The `tools/` manifest (what controls are computable)

## Procedure
1. **Pick the null family from the probe's structure** (not the domain):
   - *label-carried signal* → shuffled-label floor;
   - *high-dim / low-N decode* → ALSO a random-subspace/matched-dimension null (above-floor can be
     subspace-chance);
   - *interventions* → multi-draw matched-magnitude placebo (p95 over draws, never one placebo) +
     on/off-target **specificity** + held-out transfer + an output-integrity (fluency-class) gate;
   - *learned decompositions/fits* → a matched-capacity random-structure baseline + held-out fit;
   - *searches/selections* → a selection-spanning null (how well would the search do on nothing?).
   Combine when a probe is several of these at once.
2. **Power the null.** State N per cell and why the null can discriminate at that N; add an explicit
   **saturation guard** (the null's own score on no-signal data; if it pins near ceiling, the
   instrument is unresolved — an UNRESOLVED branch, not a REFUTE).
3. **Positive control.** Specify the planted-signal self-test the instrument must pass before real
   data: recover a known planted effect AND correctly reject a planted null.
4. **Write the validity-check list** for each expected atom kind: named checks, each with a
   machine-decidable pass condition, matching the vocabulary `gate_rules` predicates use.
5. **Amend the pre-registration** with the null battery + power statement + positive control.

## Outputs
- The amended `pre_registration.json` (nulls, power, positive control, validity checks)
- If any needed control is not computable with current tools: a `tool_gap` feedback entry
  (disposition `line.tools`), and the probe is BLOCKED until resolved — never run unadmissible.

## Checklist
- [ ] Every claimed effect has at least one null that could have absorbed it?
- [ ] Multi-draw (not single) for any intervention placebo; specificity check present?
- [ ] Saturation guard present, with the UNRESOLVED branch stated?
- [ ] Positive control planted-signal test specified before real data?
- [ ] Validity checks phrased machine-decidably, matching gate_rules vocabulary?
