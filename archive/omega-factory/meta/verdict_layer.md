# Verdict layer — project adoption note (mechanism here, rules at the line)

The factory adopts the two-part gate specified canonically in the citations repo's
**`../../citations/meta/verdict_layer.v1.md`** (2026-07-11). This note does not fork that spec; it records how
the mechanism is placed under this repo's operating model. On any discrepancy, the canonical spec
wins; propose changes there, not here.

## Placement

| Piece | Level | File |
|---|---|---|
| The gate **spec** (validity floor + graded verdict layer, V1–V7 invariants, bands, STALE/CONTESTED, ΔH/VOI) | canonical, repo | `../../citations/meta/verdict_layer.v1.md` |
| The **evaluator** (deterministic, domain-blind, stdlib; selftest) | **project runtime** | `framework/orchestrator/gate_eval.py` |
| The **atom / claim / prereg schemas** | **project runtime** | `framework/schemas/` |
| The **rules** (weighted, versioned, per-line) | **line spec** | `<line>/gate_rules.v<N>.md` (+ compiled machine copy in `<line>/execution/beliefs/`) |
| The **ledger + views** (evidence.jsonl, claims, gate_state, verdicts.md) | **line state** | `<line>/execution/beliefs/` |

## Operating rules (bindings, not new mechanism)

- The gate runs at **every loop's CHECK** (`operating_model.md` C4); no result exists outside the ledger.
- **Polya checks name claim ids** and are replayed at `/polya-debrief` against `verdicts.md` (C5).
- A `gate_rules` version bump ⇒ full verdict recompute; flipped bands are STALE-flagged for the next
  debrief. Evidence is append-only across bumps.
- The **negative-constraints view** (REFUTED/CONTESTED claims) is mandatory input to every
  `/polya-brief`.
- Atoms carry provenance per `P-PROV` — including `gate_rules_v`, so recomputes can always be audited
  against the rules in force at measurement time.

Run: `python3 framework/orchestrator/gate_eval.py --selftest` (must be green before any line relies
on a changed evaluator).
