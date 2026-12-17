# Does asking for a repeated line improve the source reading?

**Keep a reader in the loop.** We reviewed 123 new development accounts from Stack Exchange, Reddit SHP and Amazon. Twenty described a completed choice. Eleven established access to both actions. Across those eleven, neither Lean test uniquely selected a recorded action. The proposed instruction change failed on the measure it was meant to improve. The earlier study, public library, translator and reserved groups remain unchanged.

[Plan fixed before review](PLAN.md) · [Sample and source links](sample.psv) · [All dispositions](review.psv) · [Problems and limits](cases.psv) · [Results](summary.json) · [Executable walkthrough](translation.ipynb)

## What changed in the reader?

The pilot often placed both actions on one line, but its second reader rarely did. We gave the same local Phi-4 model the same numbered accounts twice with one sentence changed. The original said “They may be the same line.” The revision said “If one line names both actions, repeat that line number for first and second instead of using a neighboring line.”

Each reading has four references in source order. The first two locate the actions. The third marks the completed decision, or zero for an open question. The fourth marks an explicit purpose, or zero when absent. Any primary purpose line counts. A record without a pair requires four zeros. Invalid readings stay in the denominator with zero matches. Both readers saw the account, which could disclose the choice. Each reading was frozen before comparison. Neither the model nor the same-author inspection adjudicates truth.

| Primary classification | Accounts | Valid | Exact pair | Completed or open | Completion line | Purpose line | All four |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Both actions on one line | 25 | 18 → 16 | **3 → 3** | 13 → 9 | 9 → 8 | 11 → 9 | 1 → 1 |
| Actions on separate lines | 24 | 17 → 17 | 2 → 2 | 12 → 11 | 9 → 10 | 6 → 5 | 0 → 0 |
| Excluded | 74 | 54 → 56 | 20 → 24 | 34 → 38 | 34 → 38 | 46 → 48 | 20 → 24 |
| All natural records | 123 | 89 → 89 | 25 → 29 | 59 → 58 | 52 → 56 | 63 → 62 | 21 → 25 |
| Of which reported choices | 20 | 12 → 11 | 1 → 1 | 8 → 4 | 1 → 2 | 7 → 5 | 0 → 0 |
| Separate authored controls | 8 | 8 → 8 | 6 → 7 | 7 → 7 | 7 → 7 | 8 → 8 | 6 → 7 |

Counts show original → revised for seed 1703. Individual columns give separate agreements. A reader can identify a completion while referring to a different comparison. Only E45, an unresolved question, matched all four fields among the 49 pairs. On E47 both local readings located the two actions but omitted the reported break and its purpose. On R39 they turned the provider’s preferred venue into a completed decision.

- **All six gains and both losses were exclusions.** E59, R33, R42, R71, A36 and A52 gained an all-zero match. E34 and E70 lost one. The reader supplied pairs on 34 → 32 of the 74 exclusions and explicitly missed 5 → 8 of the 49 pairs. It introduced a false shared line on A49. Invalid outputs comprised 25 → 26 incomplete entries, 7 → 6 reversed pairs and two out-of-range entries each. There were no unfinished calls.
- **Repeat check.** At seed 1704 shared-line matches stayed at 3 of 25. Separate-line matches went from 2 to 3, exclusion matches from 19 to 23 and full matches from 20 to 24. Validity dropped from 94 to 90. Both instructions again had zero full matches on the 20 completed choices. The original instruction repeated the same usable coordinates in 81 of 123 records and the revision in 80. Each had 88 records valid on both runs. The stability run adds no independent cases.
- **Interface checks.** The revision recovered C1, the bus choice after a stated aim. Both versions assigned the neighbour’s choice to the writer on C5. Improvement on an authored example failed to transfer. The change required a gain on shared lines on both runs, with no reductions on separate lines, exclusions, full agreement or validity, and no new control failures. It failed on shared lines twice and on validity once.

[Raw numerical outputs and timings](translations.jsonl) · [Parser, fixtures and schedule](probe.py) · [Model digest, template and settings](model.json) · [Per-record comparisons](comparisons.json) · [Scoring of the references](comparison.py)

## Could a different line describe the same decision?

The primary protocol required the earliest line that names each action. The local prompts specified mention order without explicitly requiring the earliest occurrence. After freezing the scores, the original reader inspected both cited action lines together on every primary pair for the first run. We counted both actions in the same decision even when a second line was redundant or the order of the wording differed. The [line notes](alignment.psv) and [supplementary counts](inspection.json) leave the exact criterion intact.

| Reading | Exact pair | Both elsewhere | Part only | Different material | No pair | Invalid | Both actions plus completion and purpose |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 5 | 10 | 4 | 11 | 5 | 14 | 6 of 49 |
| Revised | 5 | 9 | 4 | 7 | 8 | 16 | 4 of 49 |

For the 20 completed choices, both readings covered the same four pairs under this broader check. Only A42 also matched completion and purpose. Line 4 gives both shirt styles. Line 5 narrows the product and line 10 records the purchase. In A41 the reader’s two references concern an earlier toy, and in E75 they concern a later attempt to resolve a disagreement. Repeating a number cannot fix selection of another event.

## Can unanimous readings save review work?

We checked this shortcut after seeing the results. The four calls share one model and are dependent. The [agreement audit](agreement.py) compares all four fields and retains [every case key](agreement.json). It did not remove any records.

| Four local readings | Records | Primary reported | Primary open | Primary excluded | Reported with both available |
| --- | ---: | ---: | ---: | ---: | ---: |
| Same completed pair and markers | 16 | 2 | 4 | 10 | 1 |
| Same open pair and markers | 18 | 1 | 8 | 9 | 0 |
| All say no pair | 21 | 2 | 3 | 16 | 2 |
| Differ, all valid | 28 | 5 | 6 | 17 | 1 |
| At least one invalid | 40 | 10 | 8 | 22 | 7 |

Dropping the 21 unanimous negatives would have lost a tenant's refusal of a reduced offer (R54), a homeowner's advance notice to neighbours (R61) and three open comparisons (E76, R58 and R68). Both completed choices had evidence of access to both actions. Of the 16 unanimous completions, A41 and A42 were the only primary completions. One concerned the wrong toy and the other gave a redundant line. Even the 40 accounts with an invalid reading contained ten primary completions. Do not use agreement or structural validity alone to discard cases.

## What did the two Lean tests do?

| Source | Reviewed | Reported | Both available among reported | Unresolved | Excluded | Pairs with unknown routes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Stack Exchange | 50 | 6 | 3 | 13 | 31 | 7 |
| Reddit SHP | 50 | 6 | 4 | 16 | 28 | 7 |
| Amazon | 23 | 8 | 4 | 0 | 15 | 2 |
| All | 123 | 20 | 11 | 29 | 74 | 16 |

The primary translation used Codex with [decision-translate 1.1](../../../../.claude/skills/decision-translate/SKILL.md). The source paraphrases, [access references](access.psv), [coded evidence](factors.psv) and [choices](choices.psv) are separate. A dash means nothing coded, a question mark means unknown routes. The proposal column identifies the participating action by mention position, with zero for no proposal. An odd SHA-256 integer of the source ID assigns B to the first mention. Otherwise it receives A. Lean receives only structured factors and keys. The local reader’s references never enter Lean.

| Reported subset | Choices | Goals recorded only / rival only / open | Principles recorded only / rival only / both / neither | First / second mention matches |
| --- | ---: | --- | --- | --- |
| Both available | 11 | 0 / 1 / 10 | 0 / 0 / 1 / 10 | 4 / 7 |
| Availability uncertain | 9 | 0 / 1 / 8 | 1 / 0 / 2 / 6 | 4 / 5 |
| All reported | 20 | 0 / 2 / 18 | 1 / 0 / 3 / 16 | 8 / 12 |

Eight of eleven reported choices with verified access supplied no coded goal. R54 supplied opposing principle paths. The 29 open questions received no score. Five of them had one goal direction, one had one principle direction, and E78 had conflicting goal directions. All 49 comparisons passed menu reversal, key exchange, missing evidence, unknown means and equal means checks. Changing the supplied answer left both forward results unchanged on all 20 scored choices.

**Cases with a single direction.** On exactly A39 and A41 the goal test matched neither decision. First mention matched neither and second mention matched both. On R72 the principles and first mention both matched. Second mention missed. The [additional tests](challenges.psv) were chosen after scoring. They use the same frozen Lean rules, one change at a time.

- A39 concerns cancelling a subscription. Earlier enjoyment of the magazine favored keeping it. Treating enjoyment of the thinner issue as unknown reopened the result. Continued affordability is uncertain.
- A41 concerns withholding a replacement toy. A recipient preference and a suitable offer favored giving it now. Removing either assumption reopened the result. The owner expected rapid damage. That observation raises doubt about suitability.
- R72 concerns pool registration. A household routine favored the city pool. The repeated renewals described in the account include the choice being checked. Coding earlier use as a previous act instead returned opposing paths. Neighbourhood registration was unverified.

The two hypothetical rival routes in A39 and A41 also reopened the goal comparisons. Neither is an observed outcome. [Scope checks](scope.psv) were recorded before scoring. Removing the two explicit rating decisions leaves nine available comparisons and the one contrary result. Treating A41 as an omission leaves ten available choices with no unique result. Excluding all three leaves eight. No rule advanced.

## Revisiting the original eleven

The pilot’s [independent form](../narrative-pilot/reader-form.psv) remains blank. The original reader returned to the sources for seven available pairs and four unique goal results. Four second readings concerned another event, four located part of the comparison, one found no pair and two had no usable coordinates. The [source notes](sensitivity.psv) distinguish narrower readings from hypothetical rivals. Only the price difference in A08 survived the narrower reading. E06, E11 and R06 reopened. On a separate test, giving each rival a plausible route to the same end reopened all four. The seven available pairs remained open. These are selected cases and the reader already knew the scores.

## Selection, cost and limits

The [selection](selection.sha256) took one record per unused group in the [earlier queue](../narrative-pilot/queue.psv) in hash order up to 50 per source. The original screen supplied 49 records, 13 reported choices and nine open questions. The pilot’s added screen supplied 74 records, seven choices and 20 open questions. Exclusions comprise 34 with no explicit pair, 12 about others, ten without a concrete actor, nine with a blocked action and nine with a larger menu. This selected sample cannot estimate population prevalence or search recall. Distinct groups can still include the same writer.

[Remaining development queue](remaining.psv) contains 616 Stack Exchange groups and 589 Reddit SHP groups. The Amazon candidate queue is exhausted for these screens. All 2,129 reserved records remain outside review. The previous pilot and this round together cover 213 distinct development groups, 46 reported choices and 18 with both actions available. None of those 18 produced a unique match from either test. The two sampling designs differ. No held-out estimate follows.

### Why did 17 of the 18 goal comparisons stay open?

After scoring, we grouped the original Lean outputs by the presence of a tested goal, a marked purpose and known routes. The table uses each reported choice with both actions available exactly once. The [report builder](../../../../pages/narrative_review.py) links each case to its inputs in the “Both rounds” section of the local site.

| Goal comparison | [Pilot inputs](../narrative-pilot/factors.psv) | [New inputs](factors.psv) | Total |
| --- | --- | --- | ---: |
| No goal tested, no purpose line marked | R03, R15, A13 | E71, R55, A43, A45 | 7 |
| No goal tested, purpose line marked | E09, A06 | E39, R54, R61, R79 | 6 |
| Goal tested, one route unknown | — | E63, A31 | 2 |
| Goal tested, both routes coded, both actions retained | E08, A10 | — | 2 |
| Rival alone | — | A41 | 1 |

The six accounts with a marked purpose and no matching goal code are a starting point for independent review. For instance, E39 concerns another person's privacy and R61 concerns courtesy. Check whether the wording supports the purpose and whether each action could serve it. Adding a goal alone need not distinguish the actions. In E08 both routes could serve progress. In A10 neither coded route served relief. The five principles supplied no distinction in 17 of the 18 accounts and opposing paths in R54.

### Time and source limits

| Source | Primary elapsed seconds | Local calls | Local seconds |
| --- | ---: | ---: | ---: |
| Stack Exchange | 384 | 200 | 104.4172 |
| Reddit SHP | 190 | 200 | 107.6219 |
| Amazon | 92 | 92 | 55.8676 |
| Authored controls | — | 32 | 12.6817 |

[Primary intervals](time.psv) measure first-pass wall time, including interruptions and excluding later checks. Primary session calls per record were unavailable. The 524 local calls used the pilot model, temperature zero, a context of 8,192 tokens and up to 160 output tokens. Prompt order alternated and reversed on the stability run. The two prefixes occupied 265 and 280 tokens. Hashes of the source tokens matched on all four calls for every account and control. The longest input was 3,330 tokens. These checks cannot explain the model’s internal behavior.

The source inventory uses question title and body on Stack Exchange, original poster history on Reddit SHP, and review title and text on Amazon. The study keeps paraphrases, source IDs, references and digests. Full original texts stay local. The [source links](sample.psv) identify the original Stack Exchange posts with recorded licenses where available. License metadata is absent for E44, E50 and E76. Keep raw accounts local and respect their access terms.

## Replay

Run from the project root with Python 3.10 or newer and the pinned Lean toolchain. Replay uses no model or network. The [forward run](forward.py) saved [predictions](forward.json) before the [replay](replay.py) opened the new choices. The latter also checks [pilot sensitivity](sensitivity.json). The [additional inspection](inspect_round.py) runs separately after scoring. All captures refuse overwrite. Use a new study version for changes.

```sh
study=lib/decision-principles/studies/narrative-review
(cd lib/decision-principles && lake build)
python3 "$study/replay.py"
python3 "$study/inspect_round.py"
python3 "$study/agreement.py"
python3 "$study/test_review.py"
(cd "$study" && sha256sum --check --quiet *.sha256)
python3 "$study/replay.py" --case A42
python3 "$study/inspect_round.py" --case A41
python3 "$study/sensitivity.py" --case R06
```

To check the original texts and every prompt hash, use the local collection. The last command prints only the requested development account.

```sh
corpus=../paper-copilot/data/decision-corpus
python3 "$study/replay.py" --corpus "$corpus"
python3 "$study/cohort.py" "$corpus" --read A42
```

### Independent check still needed

The [reader instructions](READER.md), [empty form](reader-form.psv) and [local helper](independent.py) cover every account, including exclusions, without exposing the primary decisions or Lean outputs in the form. The helper can validate a reading before the coordinator opens a comparison. A blank form, a copy of existing codes or a second run by the same reviewer contributes no independent evidence.
