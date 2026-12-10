# decision_patterns — MANIFEST

## What this project is

Reverse-engineer good e-commerce decisions from real cases, extract the
patterns that drove them, and use those patterns to advise on new
situations.

The pipeline does three things in sequence:

1. **Extract** — read e-commerce case studies and operator transcripts,
   split each narrative into discrete decisions, annotate each with
   structured features (situation, choice, alternatives, outcome,
   mechanism).
2. **Consolidate** — cluster annotated decisions into reusable pattern
   cards. Each card names a recurring situation and the heuristic that
   has worked.
3. **Advise** — given a new situation described by the user, retrieve
   the matching patterns and produce a structured recommendation that
   cites the source decisions it rests on.

## Scope (in)

E-commerce operator decisions in these facets (see `DOMAIN_TAXONOMY.md`):

- Lead generation / customer acquisition
- Keyword and search-intent research
- Site / e-shop build (platform, theme, IA)
- Product-page design and copy
- Logistics, fulfillment, supplier choice
- Pricing, promotions, CAC/LTV allocation
- Ad spend and channel mix

## Scope (out)

- Academic decision-theory literature. We mine practitioner sources.
- General-purpose "expert decisions." E-commerce-only by design — a
  bounded domain with measurable outcomes is what makes pattern
  extraction tractable.
- Self-help / motivational content with no concrete case behind it.

## Design principles

Inherits the ten principles in
`../journal_pipeline/PRINCIPLES.md`. Read those first. The most
load-bearing for this project:

- **State lives in the filesystem.** Every decision, pattern, and
  advisory is a file on disk with a declared schema. No agent-only
  state.
- **Gate artifacts are the evidence.** Each stage emits one named,
  validated artifact. The orchestrator checks file existence and
  schema; it never interprets agent prose.
- **Adversarial review is non-negotiable.** Pattern consolidation (C)
  and advisory output (D) each require a critic role from a different
  model family than the writer.
- **Design artifacts first.** See `ARTIFACT_SCHEMAS.md` — written
  before any prompts or orchestration code.

## Current status

| Component                  | State        |
|----------------------------|--------------|
| Design docs                | drafted      |
| Source corpus (F)          | empty        |
| Atomized decisions (A)     | empty        |
| Annotated decisions (B)    | empty        |
| Pattern library (C)        | empty        |
| Advisor (D)                | not built    |
| Orchestrator               | not built    |
| Role prompts               | not written  |

## Where to read next

1. `PIPELINE_ARCHITECTURE.md` — the F→A→B→C→D stages and roles.
2. `ARTIFACT_SCHEMAS.md` — the structured artifact at each gate.
3. `DOMAIN_TAXONOMY.md` — the e-commerce decision facets.
4. `../journal_pipeline/PRINCIPLES.md` — the load-bearing rules.

## How a future session resumes work

Run:

```
find corpus/ -name 'STAGE_*' -o -name '*.json' | sort
```

The filesystem layout reveals the current stage of every work item.
There is no separate state database, no status JSON. If this command
returns nothing, the project is in design phase and no corpus exists
yet.
