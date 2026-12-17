# Can we distinguish decisions in three more sources?

**Expand source review. Keep explanations provisional.** We reviewed 90 development records across Stack Exchange, Reddit SHP and Amazon. Seven of the 26 reported choices had evidence that the writer could take either action. Neither Lean comparison distinguished an action in those seven. No new rule was added or promoted. All 2,129 reserved records in these sources remain outside review.

[Protocol frozen before review](PLAN.md) · [Sample and source links](sample.psv) · [All 90 assessments](review.psv) · [Problems and limits](cases.psv) · [Counts](summary.json)

## From source to menu

| Source | Read | Reported choice | Both available among reported | Open question | Excluded | At least one route unknown among pairs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Stack Exchange | 30 | 8 | 2 | 6 | 16 | 2 |
| Reddit SHP | 30 | 7 | 2 | 7 | 16 | 4 |
| Amazon | 30 | 11 | 3 | 4 | 15 | 1 |
| Total | 90 | 26 | 7 | 17 | 47 | 7 |

We selected 20 original search hits and ten misses from distinct development groups per source, in hash order. Among the 60 hits, 25 supplied reported choices and 15 supplied open comparisons. Among 30 misses there was one reported choice and two open comparisons. The quotas and single comparison per record preclude a population estimate. The exclusions comprise 22 without a pair, ten concerning other people, five without an identifiable decision maker, six with a blocked alternative and four with inseparable larger menus. Some excluded records could support another question.

The [inventory code](inventory.py) verifies the original index and writer text. Stack Exchange uses the question title and body. Each entry links to the author's post and identifies its license. Reddit SHP uses the original poster's history, excluding suggested replies and votes. Amazon uses the title and review, excluding metadata ratings. A writer's explicit comparison of two ratings in A13 concerns rating the item. It supplies no purchase evidence. The repository stores paraphrases, identifiers, source hashes and line references. Use the local collections under their respective access terms.

We grouped normalized duplicate bodies, threads, network accounts and Amazon reviewers where available. We excluded entire groups tied to calibration, previous processing or the earlier Amazon reviewer. SHP lacks a reliable cross-thread writer ID. A distinct group does not guarantee a distinct person or rule out earlier exposure. The source text was visible during coding and could disclose the choice. The tests are retrospective.

## What each test could establish

| Reported subset | Choices | Goals recorded only / rival only / open | Principles recorded only / rival only / both / neither | First / second mention matches |
| --- | ---: | --- | --- | --- |
| Both available | 7 | 0 / 0 / 7 | 0 / 0 / 0 / 7 | 1 / 6 |
| Access uncertain | 19 | 3 / 1 / 15 | 0 / 2 / 3 / 14 | 9 / 10 |
| All reported | 26 | 3 / 1 / 22 | 0 / 2 / 3 / 21 | 10 / 16 |

The two tests use identical menus. Mention baselines always select an action and use source order before the hash assigns A and B. The tests can abstain or disagree. Compare the tests and baselines on the same rows. The 17 unresolved comparisons received forward results only. R01 and R20 each had one goal-based direction, with no behavioral score.

**Additional check after scoring.** On exactly the four decisions where goals picked one action, the reported action was always mentioned first. Goals matched three, always taking the first mention matched four and always taking the second matched zero. In the two decisions where the five principles picked one action, both recorded actions came second. The principles matched zero, the first mention matched zero and the second matched two. These small, selected subsets offer no evidence of an advantage over mention order. Reversing the structured menu tests key independence. It cannot remove the way writers order their stories.

- **Goals.** [CaseTrace](../../../../pages/CaseTrace.lean) calls `evidenceContrast` with the coded cues, stated purposes and possible routes. A goal that keeps both actions casts no vote. No extra motive signals or priority assumptions were supplied. E06 and R06 matched only while retaining a reported purpose. A08 matched through a price difference. E11 favored starting study although the writer kept looking for book recommendations. Removing cues reopened A08 and E11.
- **Five principles.** [Standards](../../DecisionPrinciples/Standards.lean) tests prior commitments, guidance from others, fairness, cost and trust separately. A routine pointed to the rival in E16 and A07. A prior act allowed opposing paths in E24, R06 and R10. Evidence of one previous action supplies no reason to rank consistency above stopping. None of these cases establishes access to both options.
- **Checks.** For every pair we reversed menu order, exchanged keys, removed the clues, hid one option's means and assigned both the same routes and role. The first two checks preserved which actions survived. The last three eliminated all unique directions. For each reported decision the opposite answer changed only the check against the record. No control entered the observed counts.

### What the seven available comparisons cover

| Decision family | Stack Exchange | Reddit SHP | Amazon | What is missing |
| --- | --- | --- | --- | --- |
| Work method | E08 · review or resume work | — | A10 · two browsers | Both work activities offer progress. No earlier evidence ranks the two browsers. |
| Expression or evaluation | E09 · wording a request | — | A06 · review focus, A13 · two marks | The codes cannot distinguish clarity of wording, audience usefulness or the threshold between ratings. |
| Responding to an offer | — | R03 · contact, R15 · engaging a provider | — | A declined hug gives no independent clue about motive. A high fee does not establish rival savings. |

In five of the seven available cases there was no coded goal to test. E09 and A06 include explicit purposes that lack a matching code. In E08 and A10 both actions survived the coded goal. None of the seven supplied a signal for the five principles. The [case records](cases.psv) give the actor, time window, actions, later events and limits for each comparison. This small set tests conditional reasoning on two-option menus. It cannot establish transfer to choices with several parties, sequential decisions or unobserved options.

## Independent reading and disagreement

The primary coding used Codex with [decision-translate 1.1](../../../../.claude/skills/decision-translate/SKILL.md). A local frozen Phi-4 model independently translated the numbered sources to references for actions, completion and purpose. It saw no primary labels, answer file or Lean outputs. Its [prompt and settings](second.py), model digest, [saved references and timings](second.jsonl) are frozen. Both readings were saved before comparison. The [audit](audit.json) records each discrepancy. The second pass did not verify route codes, access or inferred relevance, and no independent human adjudication took place.

| Source | Both found a pair | Neither | Primary only | Second only | Invalid second | Exact action lines | Primary elapsed seconds | Second calls / seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Stack Exchange | 8 | 2 | 2 | 11 | 7 | 2 | 123 | 30 / 19.199 |
| Reddit SHP | 13 | 3 | 1 | 7 | 6 | 2 | 126 | 30 / 16.243 |
| Amazon | 9 | 6 | 1 | 4 | 10 | 0 | 289 | 30 / 19.431 |

Of 67 structurally usable readings, 41 agreed about pair presence. Among the 30 where both identified a pair, 17 agreed on completion and 14 on the presence of a purpose. Those comparisons can concern different actions. Only E05, E15, R08 and R19 had the same two action references. Three of those disagreed on completion. In R08 the second reading pointed to a purpose stated after the initial decision, which the primary reading excluded. No exact match also agreed on both completion and purpose presence. Line agreement is a diagnostic. Different lines may describe the same action. Agreement alone cannot establish fidelity.

Primary [wall-clock intervals](time.psv) include interruptions during initial review and exclude the subsequent audit and implementation. The session does not expose primary model calls per source. There were no additional primary translation API jobs. The second pass made one local model call per record. Invalid output, incomplete generation or a reference outside the schema was preserved as unusable. Replay requires zero model calls.

## Queues and reserves

| Source | Records | Groups | Previously exposed records | Reserved records | Development records | Original development hits | Added records | Added fresh groups | Queued groups |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stack Exchange | 4,997 | 3,695 | 64 | 1,044 | 3,889 | 327 | 445 | 379 | 666 |
| Reddit SHP | 4,782 | 4,782 | 10 | 967 | 3,805 | 344 | 316 | 315 | 639 |
| Amazon | 544 | 537 | 10 | 118 | 416 | 33 | 11 | 10 | 23 |

The [original search](../../../../data_processing/experiments/local-choice-search/scan.py) produced 409, 434 and 42 hits across all splits. We applied [one revision](revision.py) only to development misses. E23 suggested paired questions, E24 stopping a repeated act and A25 conditional pricing. The revision identified those three and three sampled exclusions. The recovered examples informed the change, so independent recall remains unknown.

[queue.psv](queue.psv) accounts for 1,476 candidates across both screens. There are 66 sampled records, ten other records in sampled groups, 72 further records from the same queued groups and 1,328 remaining groups. Take only rows marked `queued` in file order within each source. The remaining 24 reviewed misses stay in [review.psv](review.psv). The [inventory](inventory.psv.gz) preserves every original ID, group, split, screen and sample slot. The 10,323 records join the previous HappyDB and Scruples inventory of 133,860 and the 1,017 donation records for a total of 145,200. This reconciles counts across six inventories. Unreviewed candidates supply no evidence.

Before a new rule test, independently check the seven available comparisons and the four decisive goal cases against the original accounts. Check both actions, timing, feasibility, the source of every cue and plausible rival means. Seek fresh pairs in at least two sources and freeze the comparison before viewing any later response. The [admission criteria](../../../../design/knowledge-library-plan.md) also require a credible rival, a counterexample and a missing-evidence check. All reviewed groups remain development material.

## Replay

From the repository root with Python 3.10 or later and the pinned Lean toolchain, run the following.

```sh
pilot=lib/decision-principles/studies/narrative-pilot
(cd lib/decision-principles && lake build)
python3 "$pilot/pilot.py"
python3 "$pilot/pilot.py" --case R06
python3 "$pilot/test_pilot.py"
(cd "$pilot" && sha256sum --check --quiet *.sha256)
```

For local verification of the original records and the one revised screen, use the corpus path. The second command prints only the specified development account locally.

```sh
corpus=../paper-copilot/data/decision-corpus
python3 "$pilot/pilot.py" --corpus "$corpus"
python3 "$pilot/inventory.py" "$corpus" --read R06
```

[Selection](selection.sha256) pins the sample, plan, inventory and translator instructions. [Coding](coding.sha256) pins the primary review and [factors](factors.psv). A question mark means unknown routes and a dash means nothing coded. A positive proposal number identifies the action that follows the practice in mention order. The other role is its alternative. Zero leaves both roles unknown. A source ID with an odd SHA-256 integer assigns B to the first action, otherwise A. Neither action's label depends on what happened.

[The separate experimental snapshot](../../../../releases/decision-principles/experimental-20261214/README.md) pins the engine. [The protocol](protocol.sha256) binds it to the replay. The initial forward run wrote [forward.json](forward.json) before the scorer opened [choices.psv](choices.psv). [The scoring driver](../standards-transfer/Run.lean) recomputes every path and the replay checks equality with [Forward.lean](Forward.lean). [Scores](scores.json), [second translation](translator.sha256), [revision](revision.sha256) and [results](results.sha256) have separate integrity checks. A rerun compares files without rewriting them. Use a new version for changes.

### Further independent review

The [reader instructions](READER.md) and [blank form](reader-form.psv) cover the seven reported comparisons with both actions available and the four unique goal results. The eleven records were selected after seeing the results. Keep the case files and Lean outputs out of the reader's materials. The [field comparison](reader.py) checks an independently completed copy without changing the study. This form remains blank. It provides no additional evidence.
