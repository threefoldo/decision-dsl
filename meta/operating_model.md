# The operating model — how the factory's power tools compose into one system

**Scope under [Foundation v2.2](../FOUNDATION-v2.2.md):** this imported operating model describes
omega-factory measurement infrastructure for research lines that explicitly adopt it. The
[project foundation](../FOUNDATION.md) governs Decision DSL's purpose, source boundary, and acceptance;
[DESIGN.md](../DESIGN.md) describes its active design approach. This page does not govern every file
or override that foundation. Within an adopting line, it coordinates the mechanisms below; defects
in those mechanisms follow that line's feedback process. Existing experiment contracts remain unchanged.

## 0. The one principle

> **Mechanism lives at the project. Specification lives at the line. State lives at the line.
> Understanding lives with the supervisor.**

The project is the **runtime**: the generic reasoning skills, the dual-loop engine, the gate
*evaluator*, the schemas, the principles. Authored once, evolved deliberately, shared by every line.

A line is a **declarative program** written against that runtime: *what* it produces
(`macro_lattice.v<N>`), *how its claims are judged* (`gate_rules.v<N>`), *what frames it*
(`LINE.md`: goal + constraints), and the *domain code* its measurements need (`tools/`).

A line's **state stays at the line**: `execution/` (runs, the belief ledger, deliverables) and
`feedback/` (defects observed on this line's floor). The runtime holds no state.

The precedent is the gate itself: `verdict_layer` (mechanism, project) vs `gate_rules.v<N>` (rules,
line) was already split this way and it is the one part of the old executive that never confused
anyone. This model applies that split to everything.

```
PROJECT  (runtime — mechanism, no state)          LINE  (program + state)
  meta/        principles · operating model         LINE.md            goal + constraints
  framework/                                        macro_lattice.v<N>.md   the deliverable hypothesis
    skills/      generic LLM skills ONLY            gate_rules.v<N>.md      the claim-judging rules
    orchestrator/  ROUND + LOOP engines,            tools/             domain code (capture, score…)
                   gate_eval.py                     inputs/            corpora, grids, fixtures
    schemas/     evidence · claim · prereg          execution/         runs · beliefs · deliverables   ← state
  lib/         shared code                          feedback/          pending.md (defect stream)      ← state
  learning/    the SUPERVISOR's understanding       LOGBOOK.md         the round history (human surface)
               surface: chat/ (CC session digests)
               + notebooks/ (experiments, data
               review) — read-only over everything
```

**`learning/` is the fourth place** — where the human comes to *understand* the LLM's output, in
two session kinds: **chat** (a Claude Code session, talking directly with the LLM; kept as dated
digests) and **notebook** (Jupyter; run experiments, review a line's real data hands-on). It
is a read-only understanding surface in the imported factory workflow: an LLM explanation or a
re-plot does not become an admitted measurement merely by appearing there. Decision DSL also stores
executable probes and recorded results under `learning/`; their evidence status depends on their
methods, provenance, and review, not their directory. A notebook run can demonstrate computation
without establishing semantic coverage. Lines using the factory gates still follow their own
admission rules. A defect discovered while learning routes through the adopting line's `feedback/`.

## 1. The three axes (why six tools are not six overlapping things)

The old confusion came from listing the tools flat. They live on three orthogonal axes plus two
cross-cutting concerns:

| Axis | Question | Tool |
|---|---|---|
| **DELIVERABLE** | what is being produced? | the line's **macro lattice** (leaf → compound → deliverable) |
| **WORK** | how does effort advance it? | the **dual loop**: round ⊃ loop ⊃ skill-invocation |
| **CHANGE** | how does the system improve? | **feedback** dispositions → version bumps → verdict recompute |
| cross-cut: **OWNERSHIP** | who authors vs runs? | project = human-authored runtime; skills executed by LLM agents; line spec human-authored; line state agent-produced |
| cross-cut: **VALIDITY** | what counts as true? | the **gate**: validity floor (admission) + verdict layer (belief) |

"Skill" now means exactly one thing: **a generic LLM reasoning procedure in
`framework/skills/`** (an agent-executed move like *decompose*, *design-null*, *verify*).
Domain code is a **tool** (line) or **lib** (project). The loop engines and human bookends are the
**orchestrator**, not skills. The word is no longer overloaded.

## 2. The correspondence table (the crossings, declared once)

These were previously enforced by repeated ad-hoc legislation ("cue-loop = one round, many loops",
"levers are loops not rounds"). Here they are structural:

| # | Correspondence | Consequence |
|---|---|---|
| C1 | **A round advances exactly one macro** — or tests the lattice itself (a `meta`-round). | Round scope is never fuzzy: name the macro (or the lattice version) in the brief. |
| C2 | **A loop ⊂ a round.** Escalations, levers, sub-questions, instrument gates, cause-vs-control shifts are all *loops*. A loop never opens, closes, or renumbers a round; only the human does, at `/polya-brief` / `/polya-debrief`. | The old rule is now derived, not restated. |
| C3 | **A skill-invocation ⊂ a loop's WORK.** Skills are generic; they read the line spec (lattice, gate_rules, tools manifest) as *parameters* and call line tools for anything domain-specific. | No line-specific skills exist. A "skill" that only works for one line is either a tool (code) or an unfinished generalization (feedback → `project.skill`). |
| C4 | **The gate runs at every loop's CHECK.** Validity floor admits or rejects the loop's measurements; admitted atoms are appended to the line's `evidence.jsonl`; `gate_eval` recomputes the verdict views. Pass/fail is for **admission only**; claims get **bands**. | No result exists outside the ledger. A loop that produced no admissible atom produced *no evidence* (which is itself recorded). |
| C5 | **Polya checks are the human-readable face of the verdict bands.** A check authored at `/polya-brief` names the claim id(s) it will read; `/polya-debrief` closes the round by replaying the checks *against the verdict view* (`verdicts.md` + the negative-constraints view). | One verification system, two faces. A round can no longer "pass its checks" while the ledger reads REFUTED — the checks *are* ledger reads. |
| C6 | **Feedback is the up-arrow, orthogonal to the work axis.** Disposition ∈ `{line.spec, line.tools, project.skill, project.engine, project.principle, drop}`. A `line.spec` promotion bumps `macro_lattice`/`gate_rules` versions; a gate_rules bump triggers verdict recompute (STALE-flagging flips); project promotions are rarer and go through the project changelog. | Three change pathways become one taxonomy with mechanical consequences. |
| C7 | **Evidence carries provenance across the split.** Every atom records the skill (`name@version`), the tools used, and the line-spec versions (`lattice_v`, `gate_rules_v`) in force when it was measured. | A shared skill can evolve without silently invalidating old evidence — the ledger knows what produced what. |

## 3. The dual loop, bound to the spec (what "run the line" means)

`round(line)` — the outer loop is the human's, the inner loop is the agent's:

```
/polya-brief (HUMAN)                      opens Round N against ONE macro (C1)
   restatement (human's words) · checks naming claim ids (C5)
   mandatory input: the line's negative-constraints view (REFUTED/CONTESTED claims)
        │
        ▼
   cue loops (AGENT, many per round — C2)          each loop:
     PLAN   pick the next probe/lever against the LATTICE; pre-register
            (claims touched, expected atoms, nulls) per schemas/pre_registration
     WORK   invoke SKILLS (generic) which call line TOOLS (domain code) → artifacts
     CHECK  validity floor → append admitted atoms to beliefs/evidence.jsonl
            → gate_eval → read bands/ΔH → CONTINUE | terminus (C4)
        │
        ▼
/polya-debrief (HUMAN)                    closes the round by replaying the checks
   against verdicts.md; adjudicates candidate claims, merges, STALE flags;
   routes feedback dispositions (C6); LOGBOOK entry is the human surface
```

FIXED within a round: the question, the anchor, the human checks, the lattice+gate versions (a
mid-round version bump is itself a `/polya-debrief`-worthy event). EMERGENT across loops:
probes, levers, sub-questions, instrument fixes.

## 4. What each role never does

- **Skills** never contain domain constants, never write outside the run directory, never stamp
  verdicts (they emit *candidate* atoms; the floor + evaluator decide admission and bands).
- **Tools** never reason (they compute); anything that needs judgment goes back through a skill.
- **The loop engine** never opens/closes/renumbers rounds, never edits `meta/` or the line spec,
  never mutates the ledger except appending atoms and regenerating views.
- **The human** never hand-patches a deliverable (defective line ⇒ fix spec/tools/skills, re-run),
  never edits computed verdict state, never lets a check bypass the ledger (C5).

## 5. Migration stance

Existing lines (`../citations/{latent_objects, representation_atlas, behavior_simulator}`, …) **stay where they
are** and keep operating under their local copies. New lines are authored in `lines/`.
Migrating a live line is an explicit, per-line decision made at one of its `/polya-debrief`s —
never a background restructure. The old `_template_three_layer/` remains as the v1 scaffold
(historical); `lines/_template/` is its v2 successor.

## 6. Provenance

Synthesized 2026-07-19 from: the executive-review discussion (six tools, five collisions), the
supervisor's design decision (*meta/framework project-level; skills only LLM skills; lattice+gates =
the line's static measurement; lines executed through skills; the dual loop refers to skills + gate +
lattice; execution and feedback stay line-local*), the gate precedent (citations `meta/verdict_layer.v1.md` vs
per-line `gate_rules.v<N>`), and the cue-loop / polya contracts already in production
(`../../citations/latent_objects/framework/skills/cue_loop/SKILL.md`, `~/.claude/skills/polya-*`).
