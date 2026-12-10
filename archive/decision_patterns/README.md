# decision_patterns

Reverse-engineer good e-commerce decisions from real cases, extract
reusable patterns, and use them to advise on new situations.

## Read in this order

1. **`MANIFEST.md`** — what this project is, current status, scope.
2. **`PIPELINE_ARCHITECTURE.md`** — the F→A→B→C→D stages and roles.
3. **`ARTIFACT_SCHEMAS.md`** — the structured artifact emitted at
   each gate. The schemas are the contract; everything else serves
   them.
4. **`DOMAIN_TAXONOMY.md`** — the controlled vocabulary of
   e-commerce decision facets.
5. **`../journal_pipeline/PRINCIPLES.md`** — the ten principles for
   long-horizon AI pipelines that this design honors.

## Directory layout

```
decision_patterns/
├── MANIFEST.md
├── PIPELINE_ARCHITECTURE.md
├── ARTIFACT_SCHEMAS.md
├── DOMAIN_TAXONOMY.md
├── README.md
├── corpus/
│   ├── F_sources/      # raw fetched cases, transcripts, posts
│   ├── A_atomized/     # narratives split into discrete decisions
│   ├── B_annotated/    # decisions with structured feature schema
│   ├── C_patterns/     # consolidated, reviewed pattern cards
│   └── D_advisories/   # advisory outputs for new situations
├── prompts/            # role prompts per stage (TBD)
└── tools/              # orchestrator + helpers (TBD)
```

## Status

Design phase. No corpus, no orchestrator, no prompts. The contracts
(architecture + schemas + taxonomy) are written so any subsequent
session — human or agent — can begin filling stages without
re-deriving the design.

## How to introspect state

```
find corpus/ -type f \( -name '*.json' -o -name '*.md' \) | sort
```

In design phase this returns nothing under `corpus/`. Once work begins,
the highest-numbered stage directory containing a file for a given
work item is its current stage.

## Next concrete step (when ready to start ingesting)

1. Write `corpus/F_sources/sources.yaml` with the first 5–10 sources.
2. Write `prompts/F_fetch.md`, then `prompts/A_atomize.md` and its
   critic. Keep prompts short — the schemas in `ARTIFACT_SCHEMAS.md`
   already specify the output shape.
3. Run F on one source. Run A on it. Inspect by hand. Iterate on
   prompts until the artifacts look right.
4. Only then write the orchestrator (≤ 200 lines).

Resist building the orchestrator before A produces clean output on a
handful of sources. The schemas might need revising once you see real
output, and the orchestrator depends on stable schemas.

## Where this fits with the rest of paper-copilot

- `../journal_pipeline/` — the F→A→B→C→D template this project
  borrows from, applied to journal-paper production.
- `../citations/` — the OpenAlex parquet corpus. Not used here
  (different domain), but the DuckDB-over-parquet pattern is reusable
  if `corpus/` outgrows JSON files.
