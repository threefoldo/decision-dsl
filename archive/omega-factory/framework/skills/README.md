# skills/ — generic LLM skills ONLY

A skill is a **generic reasoning procedure executed by an LLM agent**, parameterized by a line's
spec (lattice, gate_rules, tools manifest, inputs). Admission test (P-SKILL): **would at least two
unrelated lines use it unchanged?**

Not skills:
- **Domain code** → the line's `tools/` (or `lib/` if genuinely shared). Skills call tools;
  skills never compute.
- **The loop/round engines** → `../orchestrator/`. They *invoke* skills.
- **Human bookends** (`/polya-brief`, `/polya-debrief`) → user-level skills, outside the runtime.

Every SKILL.md is self-contained (an agent can execute from the file alone), schema-referencing
(outputs machine-checkable), and ends with a checklist answerable from outputs alone.
Agent-readability wins over human-readability on any conflict.

The working set (invoked by `LOOP.md` phases):

| skill | phase | move |
|---|---|---|
| `decompose` | PLAN | map the round's question onto the lattice → claims + probe plan + pre-registration |
| `design_null` | PLAN | construct the reachable nulls/controls that make a probe admissible |
| `run_measurement` | WORK | drive line tools → artifacts + schema-valid candidate atoms with provenance |
| `verify` | WORK/CHECK | positive-control self-tests + adversarial pass on a candidate result |
| `synthesize` | terminus | write the loop/round result doc from ledger state (never from memory) |
| `triage_feedback` | any | classify a defect → disposition {line.spec, line.tools, project.skill, project.engine, project.principle, drop} |

Versioning: bump `version:` in frontmatter on any behavioral change; atoms record `skill@version`
(C7), so evidence produced under older versions stays auditable. A skill change is a
`project.skill` promotion through feedback — never a silent edit during a run.
