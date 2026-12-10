# functional-v0.1 pilot 05

Created 2026-09-28 by `../functional-v0.1-new-pilot.py`: 20 conversations nobody has read, excluding every earlier
pilot. It is one of the fresh pilots for [Milestone 1](../../../../design/functional-v0.1/MILESTONE-1.md). No outcome
is read.

- **Phase 1** (`PHASE1.md`, no library; identical to pilots 02–03) runs first. It is library-independent.
- **Phase 2** runs on the library version frozen at that time. Its instructions file and version are recorded below
  before phase 2 runs.

## Phase 2 on general-v5 (recorded before phase 2 runs)

Library `general-v5`, frozen before this phase. Instructions: `PHASE2-general-v5.md`, which carries every correction
in the skills. Run: `pipeline.py general-v5 phase2`.

## Results on general-v5 (2026-09-28; no outcome read)

| Milestone 1 criterion | pilot 05 |
|---|---|
| 1. every record passes every check | 0 with a problem |
| 2. statements explained (≥ 90%) | 13 of 15 |
| 3. explained by a chain assuming no hypothesis (≥ 75% of explained) | 10 of 13 |
| gaps per conversation | 1.7 |

Not met. The unexplained statements, and the fixes they led to (general-v6, the task's world facts, phase-2 guidance),
are in [MILESTONE-1-LOG.md](../../../../design/functional-v0.1/MILESTONE-1-LOG.md). Because this pilot shaped those
fixes, it no longer counts toward the milestone; pilots 06 and 07 do.
