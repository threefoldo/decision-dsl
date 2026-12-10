# functional-v0.1 pilot 01: can shared rules chain on new conversations?

Written 2026-09-28, before any conversation was sent to a subagent. No outcome is read at any point in this pilot.

## Question

The shared library `general-v1` (11 rules, no domain words) was written from three conversations. On 20
conversations it has never seen:
1. How often do the chains reach any option, and reproduce what the person said they would do (the target)?
2. Which rules fire, and which never do?
3. Which gaps and unknown needs recur? These are the input to library maintenance.

This is a pilot of the pipeline and the library. It has no pass mark, and prediction accuracy is not measured.

## Method

- **Conversations:** 20, drawn with `random.Random(20260928)` from process test 03's test set (PersuasionForGood;
  its outcomes have never been read). The draw excludes the 160 conversations generated in test 03 and the three
  used to write `general-v1`. Script: `choose_conversations.py`; list: `data/ids.json`.
- **Extraction:** Claude subagents, 3 batches (7, 7, 6), following `INSTRUCTIONS.md` (written by
  `instructions.py`). The instructions follow the skills `.claude/skills/decision-*`, and are fixed before
  generation. Steps 1–3 without the library, then step 4: person facts, hypotheses, targets and gaps, never rules.
- **Assembly and search:** `pipeline.py` checks each record (quotes are in the cited turn and speaker; predicates
  are declared, person-kind, with the right arity; each fact cites a function and an evidence item). It then
  assembles the program from the facts and the fixed options, runs functional-v0.1, and summarizes. Problems are
  recorded, never repaired.

## Expected before running

- `general-v1` has no rule for "with no reason to spend, spend nothing". A refusal whose only stated reason is a
  money need will rule out giving all of the pay, then reach no option. So many *give nothing* targets are expected
  to be unreproduced, and to show up as a rule gap.
- Chains toward donating need `(values person ...)` or a peer who takes an option. Warm talk that names no goal
  will leave `reason-from-a-valued-goal` blocked.

## Results (2026-09-28; no outcome read)

`pipeline.py` → `data/summary.json`, `data/results.jsonl`, and the programs in `data/programs/`.

| Measure | Count |
|---|---|
| records passing every check (quotes, predicates, provenance) | 20 of 20 |
| programs the runtime accepts | 20 of 20 |
| programs where some chain reaches an option | 18 of 20 |
| programs where chains reach different options | 14 |
| a single prediction | 6 (4 give nothing, 2 donate a little); the other 14 tie or reach nothing |
| targets (statements of the choice) reproduced by some chain | 18 of 27 |
| "give nothing" targets reproduced | 4 of 11 |
| hypothesis facts | 27 (1.35 per conversation) |
| gaps recorded | 57 (36 predicate, 21 rule) |

**Rules:**
- `essentials-first`, `large-part-is-not-free` and `cannot-pay` never fired. Money needs were attached to other
  resources ("household money", "buying blocks for a child"), which `needed-for … essentials` does not read.
- `reason-from-a-valued-goal` fired in 28 chains, and `already-covered` in 18.

**Why 14 programs give no single prediction:** in 13 of them, the same reason reaches both *donate all* and *donate a
little*. Nothing in `general-v1` separates the size of a gift.

**Recurring gaps**, the input to library maintenance. Each count is the number of conversations raising it:

| Gap | Conversations |
|---|---|
| how much is enough or spare: "a small amount is enough", "spare money, not much", a cap | 8: 4385, 6831, 12036, 12274, 14535, 15624, 17018, 18473 |
| past giving read only as "need already met"; nothing says "gives again", or records a single past gift | 7: 6831, 9226, 10246, 12522, 17018, 19330, 19962 |
| the amount taken from the persuader's ask or figure | 6: 12274, 14149, 15624, 17018, 18473, 19962 |
| doubting that the gift reaches its goal, or needing proof or a trusted recipient | 4: 5987, 8880, 14149, 18852 |
| a resource committed to something other than essentials, or "nothing to spare" | 3: 10246, 14535, 17383 |
| `puts-first` is declared, and no rule reads it | 3: 12036, 14535, 17383 |

**Where the chains contradict the person:**
- 19962 promises $50, and 9226 promises half her earnings.
- In both, `already-covered` reads their regular giving as "need already met" and reaches *give nothing*.
- This is the past-giving gap above: one rule reading a fact in only one direction.

**Expected before running:** give-nothing targets largely unreproduced, confirmed (4 of 11). The cause was not the
one predicted: no money need reached `task-pay`. The missing "nothing to spare" and the unread `puts-first` are what
leave refusals without a chain.

**Record to review:** in 6831 the subagent added `(values person charity)` as a hypothesis mainly to connect
"helping those in need" to the charity. That comes close to writing a fact so that a rule fires, which the
instructions forbid.

## Re-extraction on general-v2 (2026-09-28; no outcome read)

`general-v2` (candidates A–E, approved by Norman) was released. All 20 conversations were extracted again by new
subagents with `v2/INSTRUCTIONS.md`, and `pipeline.py general-v2 v2` was run. The first run's records, unchanged, were
also run on v2 (`data/on-general-v2/`).

| Measure | v1 | old records on v2 | new extraction on v2 |
|---|---|---|---|
| records passing every check | 20 | 20 | 20 |
| some chain reaches an option | 18 | 18 | **20** |
| a single prediction | 6 | 4 | **9** (5 donate a little, 4 give nothing) |
| statements of the choice reproduced | 18 of 27 | 18 of 27 | **19 of 22** |
| gaps recorded | 57 | 57 | **31** (22 predicate, 9 rule) |

**Where the prediction changed.** Each change was checked against the person's words:
- **19962:** give nothing → donate (a tie between all and a little). Matches "i donate that charity … i will like to
  donate 50$". Candidate C, past giving.
- **17383:** no chain → give nothing. Matches "I would like to keep my earnings". Candidate B.
- **12036, 12274, 14149, 15624:** a tie → donate a little. Each matches a stated small amount ("I can't afford more
  than 10 cents", "I'll donate 10 cents", "I can donate 20 cents", "only a small donation"). Candidates A and E.
- **8880:** still give nothing. Its chain now goes through the person's doubt about overhead (D), not the one-way
  rule.
- **4385, one of the 3 conversations that raised no v2 gap:** a single "donate a little" in v1 became a tie. This
  is re-extraction variation, not a library effect. It shows how much a repeat extraction moves on its own.

**Candidate A works through hypotheses.** All three extractions marked `spare-only` as a hypothesis. Every chain to
donate-all assumes it is false, and with the plain reading the prediction is donate a little. `only-the-spare-part`
is listed as "never fired" only because a rule that removes an option does not appear in the chains that remain.
That is a limitation of the summary metric.

**What still ties (11):** mostly *all* against *a little*, when a reason exists and no limit is stated. "A small
amount is enough" now recurs in 4 conversations (4385, 6831, 9226, 4650), which makes it a candidate for the next
round. Also raised again:
- a doubt that shrinks a gift rather than ruling it out (14149);
- "keep all but a small part" (12274);
- money in general that is never tied to the task payment (14535, 10246).

**A flaw in both runs.** The instructions file contains the library, so subagents could read the rules before
writing the functions. The design's "step 3 without the library" was therefore not enforced in either run. Future
runs must hand the library over as a separate file, only at step 4.
