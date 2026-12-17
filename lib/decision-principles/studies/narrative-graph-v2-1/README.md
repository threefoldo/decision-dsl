# NarrativeGraph v2.1 · Reconstructing whole decisions

[Design](../../../../design/narrative-graph-v2/DESIGN.md) · [Study plan](PLAN.md) · [139 episode sheets](CASES.md) · [Results](summary.json) · [Event ledger](ledger.jsonl) · [Lean checks](Check.lean)

This is the frozen v2.1 development study. Its original plan, sampling salts, prompt text, schema IDs and archived results retain their historical names. The translator link in the frozen plan refers to a retired interface. Use [source preparation](../../../../data_processing/narrative_extraction/README.md) for new records and [v2.2](../narrative-graph-v2-2/README.md) for executable programs. This study's translation comparisons remain available for diagnosis.

**Keep bulk translation paused.** With the same [18 rules](../../DecisionPrinciples/V2/Rules.lean) and [22 knowledge entries](../narrative-graph-v2/world_kb.json), Lean found a source-supported reason for **16 of 137 actions** in two new development samples. Thirteen of those reasons depended on an explicit assumption. Five of 81 accounts with decisions had a link for every recorded event. All five had unused details. The two local translators often agreed about the choice while disagreeing about the circumstances.

The question is whether **one possible reading** can account for the reported behavior. There can be many. The record supplies the action to explain. A separate forward check removes that action and later observations. Neither check identifies the person's true motive.

## Read one story

- [H100011.1](CASES.md#h1000111) records a son who wanted his parent to be safe, announced a plan and bought tires. Classifying the purchase as a safety measure and supplying the comparison are analyst assumptions. Under those assumptions Lean connects the plan and purchase to the earlier goal. Remove that goal and both links lose credit.
- [Sai8xi5.3](CASES.md#sai8xi53) records a declined midweek theater invitation. An earlier favor suggests a possible obligation. The long drive and the time cost each provide a possible reason to decline. Lean returns separate priority hypotheses. Either can explain this decision, while earlier events in the same account remain open.
- [H30008.1](CASES.md#h300081) reports a phone purchase with no circumstances. A generic personal-fulfillment hypothesis fits either option. It stays visible and earns no evidence credit.
- [The Easter visit](../../../../design/narrative-graph-v2/DESIGN.md#the-easter-visit) illustrates the difference between a reason, a priority and a shift in attention. Inspect the reviewed episode with `show.py HappyDB-78836`.

In the full DecisionDSL workspace, run `/usr/bin/python3 pages/build_pages.py` and open `pages/own/site/run-narrativegraph.html`. Each offline page shows the problem first, then the answer-free program, reasoning steps, recorded events, alternate interpretations and checks. The page builder reads `show.py --episodes`, which verifies each graph against the ledger before returning JSON lines.

## Fresh source groups

[Selection](select_pilot.py) used a fixed hash order and the existing development groups. It excluded the earlier review queues, sampled groups and reserves listed in the [plan](PLAN.md). The [primary queue](queue.psv) contains 52 HappyDB and 20 Scruples records. Nine [out-of-scope records](unscored.psv) remain visible. Two more report plans without a recorded action. The first coding yielded no motivational tension. A separately selected [stress queue](stress/queue.psv) added 11 HappyDB and nine Scruples records screened for costs, revisions, prerequisites and substitutions. Keep these samples separate when comparing methods. Neither is a population estimate.

| Measure | Primary | Stress | Combined |
|---|---:|---:|---:|
| Source groups screened in | 72 | 20 | 92 |
| Accounts with a modeled episode | 63 | 20 | 83 |
| Accounts with multiple episodes | 25 | 15 | 40 |
| Episodes including plans without an action | 98 | 41 | 139 |
| Actions supported without extra assumptions | 0 | 3 | 3 |
| Actions conditional on assumptions | 9 | 4 | 13 |
| Generic conjectures for actions | 84 | 31 | 115 |
| Actions with a link based only on context | 3 | 3 | 6 |
| Credited actions | 9 / 96 | 7 / 41 | 16 / 137 |
| Credited events, including actions | 10 / 152 | 8 / 86 | 18 / 238 |
| Every event connected in every episode | 5 / 61 | 0 / 20 | 5 / 81 |
| Source facts outside credited paths, excluding actor and menu | 358 / 384 | 172 / 191 | 530 / 575 |
| Every event connected and every such fact used | 0 / 61 | 0 / 20 | 0 / 81 |

Of the 16 credited actions, 13 have an unopposed reason for that actor and option. Three have an explicit rule linking the reason to the action. The other two credited events are a plan and a reported positive feeling. A feeling can be consistent with a reason after the action. The 70 observed later results other than feelings remain unresolved under this library. The five accounts with all events connected are H104308, H100696, H100011, H115686 and H69977.

The forward check found a single unopposed option matching 19 records and differing from five. It found tension in three episodes and no unopposed option or tension in 110. Several options can have reasons without a basis for a unique prediction. No forecast uses an inferred priority or the recorded action.

## What counts as evidence

The [source inventory](stories.psv) lists each actor, question window, situation, menu, decision and later result. The [occurrences](events.psv) record the event codes, character ranges and SHA-256 digests of the corresponding original text. Offsets are zero-based with an exclusive end in the HappyDB text or Scruples title, space and body. The [fact table](facts.psv) separates source observations from analyst context. The [stress inventory](stress/stories.psv), [ranges](stress/events.psv) and [facts](stress/facts.psv) use the same format. The [support table](support.psv) adds ranges and a short justification for all 28 substantive earlier premises on credited paths across all returned candidates. This was a follow-up audit after scoring. It identifies where an analyst classified the means to an end or interpreted the timing of a cost. These are separately coded working references. The grouping, paraphrases and scope choices have not been independently adjudicated by a human.

[The encoder](coding.py) expands compact codes into typed data. `P`, `R`, `D`, `F` and `O` denote a plan, revision, action, later feeling and other result. `s` preserves a detail, `t` marks first disclosure at the decision, `g` gives a stated goal, `r` and `u` denote a prerequisite and its absence, and `o`, `i` and `f` denote an occasion, membership in a category and fulfillment of a norm. An option prefix marks an option category, property or access condition. A dash means no entries in that field. A proposed contrast moves both menu options and both avoidance relations into context.

[Lean](../../DecisionPrinciples/V2/Coverage.lean) records the terminal link, supporting rules, input premises, opposing reasons and unanswered objections per occurrence. A credited trace needs a substantive earlier source premise. A contextual assumption, task setting or inferred priority makes that trace conditional. A generic conjecture, an unsupported trace, an unresolved objection, a hard block or a conflicting effect receives no credit. The [account check](../../DecisionPrinciples/V2/NarrativeGraph.lean) compares the ordered episode IDs and source events. It cannot establish a causal transition across windows. Aggregate counts use the deterministic first interpretation. The case display includes every returned alternative.

Across the new episodes, removing one earlier premise at a time caused losses on 29 of 410 runs. The ledger identifies the removed atom and changed event tags. These checks hold the menu declarations and any initial plan fixed. In total 13 rules and seven [knowledge entries](knowledge.psv) contributed to credited events. Six rules and three entries did so in multiple source accounts.

| Reused knowledge | Distinct accounts on credited paths | Accounts losing credit after removal |
|---|---:|---:|
| Executing a task can serve task completion | 8 | 8 |
| A safety measure can serve a safety goal | 2 | 2 |
| Time spent can impose a time cost | 3 | 1 |

The `fresh_reuse` section of [the report](summary.json) records all seven entries, source IDs and results of 19 individual knowledge removals. A path can disappear while a different reason remains. These are reuse checks under stated classifications. They cannot verify that a local norm applies or that a translator correctly classified a situation.

## Same 2,000 rows

The [original report](../narrative-graph-v2/SCALE_2000.md) counted 1,954 action links. In the original scale review, that count survived erasing the situation and assigning the rival answer. The revised evaluator gives **zero credits across 3,908 erasures** on each version, testing both actions for every scored row. All 46 unscored records stay unscored.

| Input under the revised evaluator | Supported | Conditional | Generic | Unsupported | Conflict | Scored |
|---|---:|---:|---:|---:|---:|---:|
| Original projection | 265 | 1,429 | 259 | 0 | 1 | 1,954 |
| Corrected projection | 4 | 1,443 | 498 | 9 | 0 | 1,954 |
| Corrected narratives and dialogues | 4 | 19 | 454 | 3 | 0 | 480 |
| Corrected structured trials | 0 | 1,424 | 44 | 6 | 0 | 1,474 |

The [projection](../narrative-graph-v2/scale2000.py) preserves every ID, option key and recorded answer in order. It retires 73 test comparisons previously mapped to physical burdens, removes the automatic high-expense classification for 247 donation records and restores the source label for 20 Wikipedia cases. Coded means and hypothetical comparisons stay in context. The 1,443 development trials and 31 previously exposed check trials carry explicit task settings. The adapter withholds expected-reward comparisons for 86 incomplete and 13 inconsistent distributions. An oversized request fails with a shortfall.

Only 12 of 480 scored narrative projections connect all their **projected** events. Legacy encodings can omit entire events. The [source review](reviewed.psv) covers 23 episodes of the original 20 curated stories. Nine decisions have support and four accounts have every event connected. The 17 episodes shared with the larger roster now use identical inputs in both views. Their original 17 action targets expand to 35 events. All 34 paired outputs replay and the two graphs in each pair agree. Three additional decisions remain separate episodes in the reviewed set.

## Independent translations

Two local frozen models received the same original text, actor, window and menu for all 98 primary episodes. They received no coded answer, reference facts, other model output or Lean results. The [first format](translations/manifest.json) used lists and enums. A [second test](checklist/manifest.json) used a boolean checklist after observing format errors. This tests coding with shared segmentation and options. It does not test finding decisions or proposing a menu. Both runs retain failures. No model proposes a reasoning chain or determines the study verdict.

| Translation comparison | Compact | Checklist |
|---|---:|---:|
| Valid Phi-4 outputs | 84 / 98 | 97 / 98 |
| Valid Llama 3 outputs | 35 / 98 | 57 / 98 |
| Both valid | 31 | 56 |
| Same known action | 21 | 43 |
| Same comparable source facts | 1 | 0 |
| Same set of derived atoms | 1 | 4 |

The [occurrence audit](reading_checks.json) gives Lean the separately recorded event list after each valid translation. It compares later results by presence, matching the model vocabulary. The original and audited runs must propose the same candidates and produce the same graph and event traces. Only the inventory check can change. Each record shows the missing and extra events and the differences in comparable facts.

| Model and format | Matching event inventory | Complete on translated events | Complete with separate inventory | Complete and all comparable facts match |
|---|---:|---:|---:|---:|
| Phi-4 compact | 29 / 84 | 6 | 2 | 0 |
| Llama 3 compact | 0 / 35 | 0 | 0 | 0 |
| Phi-4 checklist | 30 / 97 | 21 | 8 | 0 |
| Llama 3 checklist | 8 / 57 | 5 | 2 | 0 |

The source comparison omits the shared actor and menu, details and first-disclosure codes outside the models' vocabulary. It compares other later results by presence. The checklist readings disagreed on access in 52 of 56 pairs and option categories in 48. For H30008.1, both recorded the purchase. Phi-4 added high expense and safety while Llama 3 added a prior plan and access to both actions. Neither reading matches the sparse original. The saved translations are diagnostic data only. The main results use the separate source inventory.

## Replay

From the repository root, use Python 3.10 or newer and the [pinned Lean toolchain](../../lean-toolchain). Default checks use only repository inputs. No inference server or external raw corpus is needed.

```sh
(cd lib/decision-principles && lake build narrative-graph-v2 && lake env lean studies/narrative-graph-v2/Verify.lean && lake env lean studies/narrative-graph-v2-1/Check.lean)
study=lib/decision-principles/studies/narrative-graph-v2-1
python3 lib/decision-principles/studies/narrative-graph-v2/test_v2.py
python3 "$study/test_scale.py"
python3 "$study/replay.py"
python3 "$study/show.py"
python3 "$study/show.py" Sai8xi5.3
python3 "$study/show.py" H100011.1 --json
python3 "$study/show.py" H30008.1 --readings
```

[Replay](replay.py) verifies the [original digests](frozen.json) and [study inputs](inputs.sha256), sends every inferred assumption list through the public evaluator and compares the graph, steps, rules and coverage. All 2,044 candidates on the archived projection and 2,043 on the corrected projection matched. [The controls](checks.py) also remove or change the answer, strip later events, reverse the input order, add unrelated knowledge and test missing premises. The default run compares the full report, event ledger and occurrence audit byte for byte. [The viewer](show.py) verifies the episode sheets and accepts any pilot, reviewed or scale ID. For a new version, supply an absent directory to `replay.py --new-output` or an absent file to `show.py --new-pages`.

To verify source selection, original event and support ranges and the exact model input digests, set `corpus` to the local decision corpus. [Source hashes](../../../../data_processing/experiments/local-choice-search/sources.sha256) pin the HappyDB CSV and Scruples archive.

```sh
study=lib/decision-principles/studies/narrative-graph-v2-1
corpus=../paper-copilot/data/decision-corpus
python3 "$study/select_pilot.py" --root "$corpus"
python3 "$study/select_pilot.py" --root "$corpus" --stress
python3 "$study/replay.py" --corpus "$corpus"
```

[Optional local translation](translate.py) needs the exact model digests from the manifests and a loopback Ollama server. The study used Ollama 0.3.6, temperature zero and seed 17. Invoke `translate.py --root "$corpus" --output NEW_DIRECTORY`, adding `--checklist` for the second format. Each run requires a separate absent directory. The original JSONL files retain normalized codes or a failure reason, plus input and response hashes. A new inference run may differ. The deterministic replay uses the saved readings.
