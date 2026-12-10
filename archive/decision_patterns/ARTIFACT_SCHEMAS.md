# Artifact Schemas

One schema per gate. The orchestrator validates these before promoting
a work item to the next stage. Every artifact embeds enough lineage to
reconstruct what produced it.

All `*.json` records use the same envelope:

```json
{
  "schema_version": "0.1.0",
  "generated_by": {
    "role": "decision_enumerator",
    "model": "claude-opus-4-7",
    "prompt_id": "A_atomize_v1",
    "generated_at": "2026-05-22T10:00:00Z"
  },
  "inputs": {
    "source_id": "...",
    "input_sha256": "..."
  },
  "payload": { ... }
}
```

`inputs.input_sha256` is the hash of the immediate upstream artifact.
This is the lineage chain (principle #8). When an upstream artifact
changes, descendants flip to stale.

---

## F — Source manifest

`corpus/F_sources/<source_id>/source.meta.json`

```json
{
  "source_id": "shopify_case_2024_artisan_candles",
  "url": "https://...",
  "fetched_at": "2026-05-22T...",
  "source_type": "case_study | podcast_transcript | reddit_thread | blog_post | interview | book_excerpt",
  "language": "en",
  "license_note": "fair-use research extract; do not redistribute",
  "sha256": "...",
  "title": "...",
  "operator": "...",
  "facet_hints": ["product_page", "logistics"]
}
```

The actual content lives next to it as `source.md` (preferred) or
`source.txt` / `source.pdf`. Plain-text form is canonical for
downstream stages.

---

## A — Decision stub

`corpus/A_atomized/<source_id>/decisions/<dec_id>.json`

```json
{
  "dec_id": "shopify_case_2024_artisan_candles__d03",
  "source_id": "shopify_case_2024_artisan_candles",
  "facet": "product_page",
  "summary": "Replaced 4-image gallery with 11-image gallery including process shots",
  "source_span": {
    "char_start": 4210,
    "char_end": 4587,
    "verbatim": "We went from four photos to eleven, and added the candle-pouring shots..."
  },
  "raw_choice": "11-image gallery with process shots",
  "tentative_alternatives": ["keep 4-image gallery", "add a video"],
  "notes_for_B": "operator mentions a follow-up A/B test; capture in B mechanism"
}
```

**Constraint.** Every field must be either grounded in `source_span`
or marked `null`. No paraphrase that goes beyond what the source
literally says.

---

## B — Annotated decision

`corpus/B_annotated/<source_id>/<dec_id>.json`

```json
{
  "dec_id": "...",
  "source_id": "...",
  "facet": "product_page",
  "situation": {
    "stage_of_business": "early_growth | scaling | established",
    "preconditions": ["low conversion rate on PDP", "high traffic"],
    "constraints": ["solo founder", "no photographer budget"],
    "metrics_before": {"conversion_rate": 0.012}
  },
  "alternatives_considered": [
    {"option": "keep 4-image gallery", "why_rejected": "couldn't show texture"},
    {"option": "add a video", "why_rejected": null, "source_silent": true}
  ],
  "choice": "11-image gallery with process shots, phone-captured",
  "outcome": {
    "metrics_after": {"conversion_rate": 0.029},
    "time_to_observe": "6 weeks",
    "directionality": "positive",
    "counterfactual_caveats": ["seasonal lift coincided"]
  },
  "mechanism": {
    "operator_reasoning": "process shots build trust by exposing craft",
    "literature_anchor": null,
    "source_silent": false
  },
  "evidence_strength": {
    "design": "before_after | a_b_test | anecdotal",
    "sample_size": null,
    "self_reported": true
  },
  "tags": ["visual_trust", "handmade", "DTC"]
}
```

Every field at any depth may be `{"value": ..., "source_silent": true}`
where the source does not address it. The schema validator checks
that no field is filled-in with a value while *also* claiming
`source_silent`.

---

## C — Pattern card

`corpus/C_patterns/<facet>/<pattern_slug>.md`

```markdown
---
pattern_id: product_page__process_photos_lift_handmade_conversion
facet: product_page
schema_version: 0.1.0
supporting_decisions:
  - shopify_case_2024_artisan_candles__d03
  - indiehackers_2023_ceramics__d07
  - reddit_ecom_2024_leather__d01
contradicting_decisions:
  - shopify_case_2023_dropship_phone_case__d04
confidence: 0.62
last_reviewed: 2026-05-22
review_artifact: product_page__process_photos_lift_handmade_conversion.review.md
---

# When to apply

Handmade or craft-positioned DTC stores with low PDP conversion and
existing organic traffic.

# The pattern

Add 6–12 process / behind-the-scenes photos to the product gallery.
Use phone-quality if studio is not affordable; authenticity beats
polish in this niche.

# Why it works (per the sources)

Process photos function as trust signals: they substitute for the
in-store handling experience customers cannot get online.

# Boundary conditions / anti-patterns

- Does **not** apply to commodity / dropship products
  (`shopify_case_2023_dropship_phone_case__d04`: process photos *hurt*
  conversion when the "process" is just a Chinese supplier warehouse).
- Does not apply when traffic is paid-search high-intent — those
  buyers are price-shopping, not story-shopping.

# Evidence

| Decision | Design   | Direction | Sample | Notes              |
|----------|----------|-----------|--------|--------------------|
| ...      | A/B      | +144%     | n=2400 | strongest evidence |
| ...      | before/after | +91% | self-reported | seasonal caveat   |
```

The companion `*.review.md` file is written by the C-stage critic and
must end with a `Verdict:` line of `confirm`, `revise`, or `demote`.

---

## D — Advisory

`corpus/D_advisories/<situation_id>/advisory.md`

```markdown
---
situation_id: 2026_05_user_handmade_leather
generated_at: 2026-05-22T...
patterns_consulted:
  - product_page__process_photos_lift_handmade_conversion
  - product_page__above_the_fold_social_proof
schema_version: 0.1.0
---

# Situation summary
[restated by the advisor from the user's situation.md]

# Applicable patterns
1. `product_page__process_photos_lift_handmade_conversion` — applies
   strongly. Boundary conditions all clear.
2. ...

# Recommendation
[concrete action the operator can take, derived from patterns]

# Conflicts
[any case where applicable patterns disagree]

# Confidence notes
[evidence count, recency, what would raise/lower confidence]

# Citations
[the supporting B decisions and F sources, by id]

# Skeptic
[written by the adversarial critic; the most plausible reason this
recommendation fails *here*]
```

The advisory is incomplete until the `## Skeptic` section is filled
in by an agent in a separate context.

---

## Validation checklist

The orchestrator's gate check at each stage:

- **F gate.** `source.meta.json` exists, `sha256` matches stored
  content, `source_type` in allowed enum.
- **A gate.** Every decision JSON validates. Critic diff exists. No
  critic-found decision is missing from the writer's set.
- **B gate.** Every A decision has a corresponding B record. Schema
  validates. No field carries both a value *and* `source_silent: true`.
  Critic `review.json` exists per decision.
- **C gate.** Pattern card front-matter validates. Every cited
  decision id resolves. `review.md` exists and ends in
  `Verdict: confirm`. Patterns with `Verdict: demote` move to
  `candidate_patterns/`.
- **D gate.** Advisory schema validates. All cited pattern ids
  resolve. `## Skeptic` section present and non-empty.
