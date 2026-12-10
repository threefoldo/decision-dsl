# DecisionDSL Skills and Processes Catalog (v1)

## 1. Overview

DecisionDSL runs under Ratchet 5.4 with one primary domain Process Model (`two-loop-discovery`) built from five reusable stage/cycle skills, deterministic synthesis/search scripts, and five automated behavioral test suites.

## 2. Artifact Types

See `releases/types.v1.yaml` and `releases/r1/artifacts.md`:
`source-case`, `observation-store`, `concept-synthesis`, `representation-review`, `rule-search`, `explanation-review`, `theory-library`, `discovery-run`, `dsl-program`.

## 3. Processes

### two-loop-discovery

Defined in `library/processes/two-loop-discovery.v1.md` (index id: `process-two-loop-discovery`, problem: `discover-rules`).

1. **Initialize run** — `cycle-controller` (`cycle.py init`): freeze source snapshots, bounds, and optional prior theory.
2. **Observation stage** — `decision-observation-stage`: read `source-case`, write `observation-store`.
3. **Concept stage** — `decision-concept-stage` using `typed-constructors` + `concept-synthesis`: read `observation-store`, write `concept-synthesis`.
4. **Representation review** — `decision-evaluation-stage` (phase `representation`): read `source-case`, `observation-store`, `concept-synthesis`; write `representation-review`. Gate to Step 5 or route upstream.
5. **Rule stage** — `decision-rule-stage` using `typed-constructors` + `rule-search`: read fixed representation + rule templates; write `rule-search`.
6. **Explanation review** — `decision-evaluation-stage` (phase `explanation`): read representation + `rule-search`; write `explanation-review`, update `theory-library`, finalize `discovery-run`.

## 4. Skills and Scripts

| ID | Form | File | Reads | Writes |
|---|---|---|---|---|
| `decision-observation-stage` | skill | `.claude/skills/decision-observation-stage/SKILL.md` | `source-case` | `observation-store` |
| `decision-concept-stage` | skill | `.claude/skills/decision-concept-stage/SKILL.md` | `observation-store`, `theory-library` | `concept-synthesis` |
| `decision-rule-stage` | skill | `.claude/skills/decision-rule-stage/SKILL.md` | `observation-store`, `concept-synthesis`, `theory-library` | `rule-search` |
| `decision-evaluation-stage` | skill | `.claude/skills/decision-evaluation-stage/SKILL.md` | `source-case`, `observation-store`, `concept-synthesis`, `rule-search` | `representation-review`, `explanation-review` |
| `decision-discovery-cycle` | skill | `.claude/skills/decision-discovery-cycle/SKILL.md` | run state, gate reviews | cycle transitions, `discovery-run` |
| `cycle-controller` | script | `.claude/skills/decision-discovery-cycle/scripts/cycle.py` | run config, stage outputs | frozen requests, routing state |
| `typed-constructors` | script | `.claude/skills/decision-discovery-cycle/scripts/constructors.py` | frozen stage request | concept/rule constructor outputs |
| `concept-synthesis` | script | `.claude/skills/decision-concept-stage/scripts/synthesis.py` | `observation-store`, primitives | `concept-synthesis` |
| `rule-search` | script | `.claude/skills/decision-rule-stage/scripts/search.py` | reviewed facts, rule templates | `rule-search` |
| `racket-functional-v06` | script | `lib/representation/functional-v0.6/search.rkt` | DSL facts & library | forward proof chains |
| `build-pages` | script | `pages/build_pages.py` | workspace records & experiment JSONs | `pages/own/site/` Console pages |
