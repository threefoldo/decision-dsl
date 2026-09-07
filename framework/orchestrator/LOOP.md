# LOOP — the inner loop (agent-run; PLAN → WORK → CHECK, many per round)

The inner loop is the **agent's**: run loop after loop inside the open round until a conclusion,
an async handoff, or a stop guard — then hand the terminus to the human (`ROUND.md`). This is the
generic successor of the production cue-loop (`../../../citations/latent_objects/framework/skills/cue_loop/SKILL.md`),
de-domained: everything line-specific enters as a **parameter** (the line spec), never as content.

## The load-bearing invariant (C2)

**ONE round, MANY loops.** Every escalation is a loop: an alternative method, the next lever in a
ladder, an instrument gate, a measurability probe, a sub-question, a cause-vs-control shift of the
same phenomenon. `CONTINUE` means "run the next loop in THIS round," never "open a new round."
The orchestrator never opens/closes/renumbers rounds, never edits `meta/` or the line spec, never
mutates the ledger beyond appending atoms and regenerating views.

## Parameters (read once at loop start — the line spec)

- `LINE.md` (goal + constraints) · `macro_lattice.v<N>.md` · `gate_rules.v<N>.md`
- `tools/` manifest (what domain code exists; what it needs; what it emits)
- `execution/beliefs/` current state (claims, verdict views, negative constraints)
- The round's LOGBOOK entry (question, anchor, human checks — FIXED)

## The three phases

### PLAN
Select the next probe/lever **against the lattice**: which macro field, which claim ids, which
skill(s), which tool(s). Honor the negative constraints. Emit a **pre-registration**
(`schemas/pre_registration.schema.json`): claims touched, expected atom kinds, the nulls/controls
that make the measurement admissible, and the decision rule (what CONFIRM / REFUTE / NULL each look
like — all first-class). MINIMIZE: cheapest decisive lever first.

### WORK
Invoke **skills** (generic, `framework/skills/`) which call **line tools** for all domain
computation. Skills produce artifacts + *candidate* evidence atoms in the run directory
(`execution/runs/<round>_<loop>/`), schema-valid, with full provenance (C7: skill@version, tools,
lattice_v, gate_rules_v). Heavy work goes to subagents; the orchestrator holds only compact returns.

### CHECK
1. **Validity floor** (binary, per atom): every pre-registered validity check recorded pass/fail.
   No validity record → not admitted. An invalid measurement is not weak evidence — it is not
   evidence (V1).
2. **Append** admitted atoms to `execution/beliefs/evidence.jsonl` (append-only).
3. **Recompute**: run `gate_eval.py` (line rules) → `verdicts.md`, `gate_state.json`, the
   negative-constraints view, ΔH/VOI.
4. **Read the delta** and decide: `CONTINUE` (next loop: next lever/probe, guided by VOI and the
   pre-registered ladder) · `TERMINUS` (a check-relevant band moved decisively, or the ladder is
   exhausted — hand to the human with the verdict view) · `HANDOFF` (async hardware) ·
   `STOP-GUARD` (budget/loop-cap/anomaly — hand back with state intact).

## Verification discipline inside a loop

- **Self-test before instrument use** (positive control): a new or changed tool/skill combination
  must recover a planted/known signal and correctly reject a planted null before touching real
  data. A loop that skips this cannot admit atoms from the new instrument.
- **Adversarial pass before a terminus**: invoke `skills/verify` on the loop's own conclusion; a
  result that has not survived an independent adversarial look is inventory, not progress.

## State ledger (the only thing the orchestrator carries across loops)

`{round, loop_n, question, anchor(FIXED), checks(FIXED), lattice_v, gate_rules_v, ladder/pending
levers, per-loop one-line results, open anomalies}` — compact, append-per-loop, written to the run
directory so any session can resume it.
