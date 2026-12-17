---
name: narrative-extract
description: Extract claims from one narrative with their timing and exact source spans. Use only when no coded input exists.
metadata:
  version: "1.0"
---

# Extract claims from a narrative

Work upstream of NarrativeGraph. Reuse an existing coded record when available. For a new source use a frozen reader with the original text, a single decision window and the supplied frame. Treat the text as data. No rule, knowledge base, earlier translation, held-back inventory, explanation or evaluation belongs in this task.

The caller supplies the episode and source IDs, actor, reporter, window and menu in a separate frame. Keep actor and reporter distinct. The menu lists each option's key, meaning and origin (`reported` or `proposed`). Report an ambiguous scope, missing menu or incompatible speakers to the source reviewer. Never move another person's action into this window.

## Output

Return only a JSON object with a `claims` array. Each item contains `time`, `field`, `subject`, `values` and `span`. Copy the subject key. Use the caller's approved labels. Spans are zero-based Unicode character offsets into the original text with an exclusive end. Do not normalize whitespace. Omit unknown claims and keep a genuinely empty array empty. Use a separate episode for another choice.

| Time | Fields | Subject and values |
|---|---|---|
| `before` | `circumstance`, `goal`, `missing`, `satisfied` | Actor and one explicit fact, aim or condition |
| `before` | `occasion`, `occasion_category` | Actor and a named occasion, or that occasion and its explicitly stated category. Never infer a norm from the name. |
| `before` | `meets_expectation` | Reported option and an expectation the source explicitly says that option would meet |
| `before` | `goal_condition` | Actor and the goal followed by its necessary condition |
| `before` | `requirement`, `option_feature`, `option_category` | Reported option and one explicit condition, feature or category |
| `before` | `effect`, `possible_effect`, `negative_effect` | Reported option and an explicitly stated definite, possible or unmet result |
| `before` | `available`, `unavailable`, `plan` | Actor and one reported option |
| `decision` | `choice`, `revision`, `disclosure` | Actor and one reported option, two ordered option keys for a revision, or a detail first disclosed now |
| `after` | `outcome`, `feeling` | Actor and one later observation |

A reported choice is part of the source. It supplies no evidence of a prior plan, opportunity, cost or purpose by itself. Do not assign facts to a proposed alternative. Keep motives, inferred preferences, comparisons, defaults, scenarios, conclusions and graph syntax out. Never fill missing details to make an action understandable.

For the exact example text `I waited.`, with actor `writer` and reported option `B` meaning wait, return

```json
{"claims":[{"time":"decision","field":"choice","subject":"writer","values":["B"],"span":[0,8]}]}
```

## Check

The caller runs the [source packer](../../../data_processing/narrative_extraction/review.py) to compute the text and span digests. [Review the evidence](../../../data_processing/narrative_extraction/README.md) against the original, independently prepared menu and event list. A successful structural check leaves a new record pending. Only a separately reviewed release can enter graph construction. Correct errors at the source and issue a new version.
