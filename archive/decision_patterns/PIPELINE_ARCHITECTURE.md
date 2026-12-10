# Pipeline Architecture

Five stages, one named gate artifact per stage. The orchestrator checks
artifact existence and schema validity — it makes no judgment calls.

```
F ──► A ──► B ──► C ──► D
Fetch  Atomize  Bind   Consolidate  Decide
       (split)  (feats) (patterns)  (advise)
```

## F — Fetch

**Goal.** Acquire raw source material into a permanent local store.

**Inputs.** A `sources.yaml` listing URLs, podcast feeds, paper DOIs,
case-study identifiers, Reddit thread URLs.

**Work.** Download, transcribe (audio → text via local Whisper or
similar), strip boilerplate. Each source becomes a single file with a
stable identifier.

**Gate artifact.** `corpus/F_sources/<source_id>/source.{md|txt|pdf}`
plus a sibling `source.meta.json` recording `{source_id, url,
fetched_at, source_type, license_note, sha256}`.

**Roles.** Fetcher only. No interpretation at this stage.

## A — Atomize

**Goal.** Split one source narrative into discrete decision events.
A single case study may yield 1–30 decisions.

**Inputs.** One `F` source.

**Work.** A writer agent extracts every decision the narrator
describes. For each, it captures the literal span from the source
(what the source actually says), assigns a tentative facet
(`keyword_research`, `product_page`, etc. — see `DOMAIN_TAXONOMY.md`),
and emits a stub record. **No interpretation, paraphrase, or
generalization at this stage.** The job is faithful enumeration.

**Gate artifact.** `corpus/A_atomized/<source_id>/decisions/<dec_id>.json`,
one file per decision. See `ARTIFACT_SCHEMAS.md#A-decision-stub`.

**Adversarial check.** A second agent (different model family) reads
the source independently and lists decisions it found. Gate passes
when overlap ≥ a configured threshold and no critic-found decision is
missing from the writer's set. Discrepancies are written to
`A_atomized/<source_id>/critic_diff.json` for resolution.

## B — Bind features

**Goal.** For each atomized decision, fill in the structured feature
schema: situation, constraints, alternatives, choice, outcome,
mechanism, evidence-strength.

**Inputs.** One `A` decision stub plus the source it came from.

**Work.** The writer fills the schema using the source text only.
Fields where the source is silent must be marked `null` with a
`source_silent: true` flag — never invented. The mechanism field
asks "*why* did the operator believe this would work?" and must quote
or paraphrase the source's reasoning, not the writer's.

**Gate artifact.** `corpus/B_annotated/<source_id>/<dec_id>.json`
conforming to the B schema. The orchestrator validates schema and
checks that every `A` decision has a `B` counterpart.

**Adversarial check.** Critic agent verifies that every non-null
field has a defensible source span. Findings written to
`B_annotated/<source_id>/<dec_id>.review.json`.

## C — Consolidate patterns

**Goal.** Cluster B decisions into reusable pattern cards. A pattern
is a recurring (situation → choice → outcome) triple that has been
seen across multiple sources with consistent direction.

**Inputs.** All validated B records.

**Work.** Cluster by facet + situation features (embedding-based
recall, then LLM judgment for merge/split). For each cluster,
synthesize a `pattern card`: when this situation arises, this choice
tends to work, with this mechanism, and these are the boundary
conditions where it fails (anti-patterns).

A pattern card must cite ≥ N supporting B decisions (default N=2) and
note any contradicting B decisions. Single-source claims become
`candidate_patterns/` — kept for future evidence but not promoted.

**Gate artifact.** `corpus/C_patterns/<facet>/<pattern_slug>.md` with
front-matter recording `{supporting_decisions: [...],
contradicting_decisions: [...], confidence, last_reviewed}`.

**Adversarial check.** A critic agent from a different model family
reads each pattern card and the cited supporting decisions and judges
whether the pattern generalizes or merely restates one source. Output
in `C_patterns/<facet>/<pattern_slug>.review.md`. Patterns that fail
adversarial review are demoted to `candidate_patterns/`.

## D — Decide (advisory)

**Goal.** Given a user-described new situation, produce a structured
recommendation grounded in pattern cards.

**Inputs.** A `situation.md` written by the user describing the new
case: facet, constraints, current options under consideration, what
"good" looks like.

**Work.** Retrieve patterns whose situation features overlap. For each
retrieved pattern, present:

- the recommendation it implies for *this* situation;
- the supporting decisions (source citations);
- the boundary conditions / anti-patterns that may disqualify it
  here;
- a confidence based on supporting-evidence count and recency.

Where patterns conflict, list both with the conflict explicit.

**Gate artifact.** `corpus/D_advisories/<situation_id>/advisory.md`
with structured sections {Situation Summary, Applicable Patterns,
Recommendation, Conflicts, Confidence Notes, Citations}.

**Adversarial check.** A critic role plays "skeptical operator": for
each recommendation, name the most plausible reason it would fail
*here*. Critic output is appended to the advisory as a `## Skeptic`
section. The advisory is not "done" until the skeptic section exists.

## Roles summary

| Stage | Writer role         | Adversarial role          |
|-------|---------------------|---------------------------|
| F     | Fetcher (script)    | —                         |
| A     | Decision-enumerator | Decision-finder (critic)  |
| B     | Feature-annotator   | Source-grounding auditor  |
| C     | Pattern-consolidator| Generalization skeptic    |
| D     | Advisor             | Skeptical operator        |

Where possible, the critic uses a different model family than the
writer (Claude vs GPT vs Gemini). Where unavailable, role separation
is simulated by clearing context (principle #3).

## Orchestrator

To be built last. It will be ≤ 200 lines and do only:

1. Walk `corpus/` and for each work item find the highest stage with
   a valid gate artifact.
2. Dispatch the next stage's writer + critic prompts.
3. Validate emitted artifacts against the schema.
4. Promote work items whose gates pass; flag others.

No transcript parsing. No "I'm done" detection. Files only.

## Non-goals

- No automatic publication of advisories. Output is local.
- No live data scraping of competitors. The corpus is curated.
- No fine-tuned model. The pipeline is retrieval + prompted reasoning.
- No replacement for an operator's domain judgment. The advisor
  surfaces patterns; the human decides.
