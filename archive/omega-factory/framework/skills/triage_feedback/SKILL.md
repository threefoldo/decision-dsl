---
name: triage_feedback
version: 1.0
description: Classify a defect observed on a line's floor into the C6 disposition taxonomy — {line.spec, line.tools, project.skill, project.engine, project.principle, drop} — with the evidence for that routing. Agents triage and propose; only the human promotes (at /polya-debrief for line.spec, via project changelog for project.*).
---

# triage_feedback — route the defect to the layer that caused it

A gate failure or bad output can mean: the agent missed the spec, the spec was unclear, the tool is
broken, the skill is under-general, the engine mis-orchestrated, or the macro hypothesis itself is
the wrong shape. Triage distinguishes these; mis-routing (e.g. patching a deliverable when the
lattice is wrong) is how factories rot.

## Inputs
- The defect: what was observed, where (run dir / atom / doc), expected vs actual
- The line spec (lattice, gate_rules, LINE.md), the invoked skills@versions, tools+configs

## Procedure — ask in this order (cheapest cause first)
1. **Execution slip?** Would re-running the same skill+tool+spec produce the right output?
   → `drop` (record the flake; no promotion) — but three of the same flake is a pattern: continue.
2. **Tool defect?** Does the tool compute wrongly / lack a needed capability?
   → `line.tools` (or `project.lib` if the tool is shared).
3. **Spec ambiguity or wrong hypothesis?** Did the agent obey the spec and still produce a defect?
   Distinguish: unclear wording (`line.spec`: clarify, no version bump) vs the macro/rule itself
   mis-shaped (`line.spec`: **lattice/gate_rules version-bump candidate** — the discovery-instrument
   signal, P-DISC; state what the failure says the next version should change).
4. **Skill under-generalization?** Did the skill need domain knowledge it didn't have, or embed an
   assumption from another line? → `project.skill` (propose the parameterization that fixes it).
5. **Engine defect?** Did ROUND/LOOP orchestration itself misbehave (round/loop confusion, ledger
   mutation, skipped floor)? → `project.engine`.
6. **Principle conflict?** Do two project rules contradict on this case? → `project.principle`
   (quote both).

## Outputs
Append to `<line>/feedback/pending.md`:
`| date | defect (one line) | evidence (path) | disposition | proposed fix | status: pending |`
Project-disposition entries are ALSO mirrored to `feedback/pending.md` (the runtime's own
intake), since line debriefs don't adjudicate project changes.

## Checklist
- [ ] Disposition chosen by the ordered test, with the discriminating evidence stated?
- [ ] Lattice-shape defects flagged as version-bump candidates with the suggested change?
- [ ] No fix applied in-band (triage proposes; promotion is human)?
