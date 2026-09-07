# ROUND — the outer loop (human bookends; one round advances one macro)

The outer loop is the **human's**. Agents never open, close, or renumber a round; they run the inner
loop (`LOOP.md`) between the bookends. Interface skills: `/polya-brief`, `/polya-debrief` (user-level
skills; this file is the factory-side contract they bind to).

## Opening — `/polya-brief` against a line

Inputs the brief MUST consume:
1. **The line spec**: `LINE.md`, current `macro_lattice.v<N>.md`, current `gate_rules.v<N>.md`.
2. **The negative-constraints view** from `<line>/execution/beliefs/` (current REFUTED/CONTESTED
   claims + rationales). A brief that re-proposes a dead claim must say why (stronger tool + new
   reason), or it is rejected at the gate of the brief itself.
3. The LOGBOOK's prior rounds (have we seen this problem before?).

**Before question 1 (RULE, human-ordered 2026-07-23): explain the round.** The brief opens with a
short plain-language section — (1) the round's GOAL, (2) the PLAN (the loops, in order), (3) at
least one CONCRETE WORKED EXAMPLE (a real input walked through what the round will do to it, with
real or realistic values). The human answers the gates from understanding, not from compressed
jargon. Only then ask the restatement.

Outputs the brief MUST produce (LOGBOOK entry, newest-first):
- **Scope (C1)**: the ONE macro this round advances — or the lattice/gate version it tests
  (a *meta-round*). Named explicitly.
- **Restatement**: the problem in the human's own words, verbatim.
- **Checks (C5)**: 1–3 pre-authored criteria, each naming the **claim id(s)** it will read and the
  band/observable that satisfies it. First-class either way (a REFUTED band can *satisfy* a check).
  A check that names no claim id is `(vague — accepted)` and flagged.
- **Round state**: `open`, with the lattice + gate_rules versions in force (FIXED for the round).

## During — the inner loop runs

Many `LOOP.md` iterations, autonomously, within this one round (C2). The human may steer inline;
steering never renumbers the round. Mid-round events that pause for the human: an instrument-gate
failure that requires a spec change, an async hardware handoff, a stop guard, a proposed
lattice/gate version bump (that is debrief business, never an agent edit).

## Closing — `/polya-debrief`

1. **Replay the checks against the ledger**: open `<line>/execution/beliefs/verdicts.md` (regenerate
   first if evidence changed) and read each check's named claims. The checks are *reads of the
   verdict view* — there is no second verification channel.
2. **Adjudicate**: candidate claims (admit/reject), proposed merges, STALE flags from any rules
   bump, disposition of every `feedback/pending.md` entry (C6 taxonomy).
3. **Decide the fork**: harvest+close · deepen (new round, new brief) · redirect · retire. Version
   bumps to `macro_lattice`/`gate_rules` happen here, with written rationale, and trigger recompute.
4. **Write the LOGBOOK close** (what happened / verified / learned / open questions / decision) —
   the human surface; the ledger stays the machine surface.

## Invariants

- One round = one macro or one lattice test (C1). If the work outgrew the macro, that is a finding
  for the debrief, not a license to widen mid-round.
- Rounds are numbered by the LOGBOOK's highest N + 1, by the human, at the brief. Nothing else
  numbers rounds.
- A round without pre-authored checks is not open; a round whose checks were never replayed is not
  closed.
