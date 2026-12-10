# schemas/ — the machine contracts across the runtime/line split

Three contracts hold the system together; everything else is prose:

| schema | written by | consumed by |
|---|---|---|
| `pre_registration.schema.json` | `decompose` + `design_null` (PLAN) | `run_measurement` (WORK), `verify`, the CHECK floor |
| `evidence_atom.schema.json` | `run_measurement` (candidates) → LOOP CHECK appends admitted atoms | `gate_eval.py`, `synthesize`, future audits |
| claims / rules / gate-state | see the canonical verdict-layer spec (`../../meta/verdict_layer.md`); claim files follow the template established in `_template_three_layer/execution/beliefs/` | `gate_eval.py` |

Load-bearing fields:
- `evidence_atom.validity` — every pre-registered check recorded pass/fail; **no record ⇒ not
  admitted** (V1). The floor is a reader of this field, not a separate ceremony.
- `evidence_atom.provenance` — `skill@version`, tools, `lattice_v`, `gate_rules_v` (C7/P-PROV).
- `evidence_atom.adversarial_class` — granted only by `verify` for survived falsification attempts;
  gates the V5 SUPPORTED-STRONG cap.
- `pre_registration.decision_rule` — CONFIRM/REFUTE/NULL all first-class, written before WORK.

Validate with any JSON-Schema validator; schemas are draft 2020-12, dependency-light on purpose.
