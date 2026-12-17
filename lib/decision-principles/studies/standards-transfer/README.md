# Can the same five principles explain choices outside fundraising?

We tested the unchanged Lean rules for prior commitments, social influence, fairness, perceived cost and trust on HappyDB and Scruples. The two sources are short happy-event accounts and anonymous requests for judgment. We used the writer’s account and excluded reader judgments. A record can contain several decisions. This run focuses on one decision per record.

## Selection

The inventory reconciles 101,094 HappyDB records and 32,766 Scruples posts. The original screen reproduced 206 and 6,460 hits respectively. The development groups contain 59,979 and 26,194 records. Groups reserved for later work contain 15,603 and 6,558. Earlier examples and their groups account for 25,512 and 14 records. Neither reserved group was sampled.

The first pilot takes 20 development hits and ten misses per source. An additional 12 HappyDB and 15 Scruples examples were selected with more specific searches. HappyDB had no further match for the first fairness pattern. One round of revised searches on unused development groups located 215 additional candidates. We reviewed three HappyDB and nine Scruples accounts from that queue. Each topic in the revised HappyDB search supplied only one account. Results from those searches are exploratory. See PLAN.md and RECHECK.md for the order of work.

Source IDs beginning with H are HappyDB hmid values. S precedes the Scruples post_id. The text-free inventory.psv.gz groups by writer when available and by normalized duplicate text. Each sample file contains source text digests. The new queue is tracked separately from the frozen initial selection. Scruples has no reliable author field here. Cross-posts and earlier exposure cannot be completely ruled out.

| Group | Read | Decisions | Explicit comparisons | Assumed alternatives | Excluded |
| --- | ---: | ---: | ---: | ---: | ---: |
| HappyDB | 45 | 19 | 1 | 18 | 26 |
| Scruples | 54 | 38 | 26 | 12 | 16 |

Of 40 original hits, 21 yielded a comparison. Of 20 misses, 12 did. Five of those misses were HappyDB events with assumed alternatives. Six of the seven Scruples decisions from misses had explicit comparisons. The original search misses useful cases. Neither screen estimates population frequency.

## What was run

Codex translated situations and facts into cases.psv. The two actions are assigned keys by a hash of the source key before scoring. The focal act is the practice, opportunity or proposal being tested. Whether the person selected it is recorded separately in choices.psv. An explicit comparison means both actions are described or contrasted in the narrative. It cannot certify real-world access. Assumed comparisons add a plausible alternative such as skipping an activity.

The CaseTrace driver calls evidenceContrast with cues, stated goals and possible routes. No additional motive is supplied in this comparison. The second driver calls Standards.tests on the same options using only the signals for the five principles. These are separate tests with different inputs. A qualifying chain needs a single survivor and a conditional result. No rule fires on a missing signal set. An incomplete chain remains visible. No number of hypothetical tests contributes a vote.

For each case we reverse the menu, rename both keys, change only the observed choice, remove the evidence and give the rival the same opportunities. We also remove each signal individually and reverse priority among distinguishing chains. The observed answer affects only scoring. These checks do not certify the translation.

## What changed

| Comparison | Recorded only | Rival only | Both directions | No distinction |
| --- | ---: | ---: | ---: | ---: |
| Five principles · HappyDB | 2 | 1 | 0 | 16 |
| Five principles · Scruples | 7 | 3 | 1 | 27 |
| Five principles · all | 9 | 4 | 1 | 43 |

The older goal comparison matched 26 choices, contradicted three and left 28 open. Four of its open cases gained a matching conditional path in the separate test. Three of those four required an assumed rival. The other was Saesvfr, where the writer considered previous contributions sufficient. No aggregate improvement is claimed.

In Saiy2tk a writer had regularly initiated contact while a friend never did. Repeating the habit favors reaching out. Matching the friend’s effort favors stopping. Removing the routine leaves stopping. Removing the stated imbalance or the friend’s behavior leaves reaching out. Stopping was recorded. The priority is unknown.

| Principle | Recorded path | Rival path | Incomplete |
| --- | ---: | ---: | ---: |
| Prior commitments | 4 | 5 | 0 |
| Social influence | 1 | 0 | 2 |
| Fairness | 1 | 0 | 0 |
| Perceived cost | 3 | 0 | 1 |
| Trust requirements | 1 | 0 | 4 |

These are path counts. The two paths in the friendship example enter separate rows. Of 57 cases, 19 triggered a test. Five of those had incomplete tests alone. The other 38 had no relevant signal combination.

Perceived cost yielded matching paths in both sources. H82998 describes a low-priced item for a baby, with passing on the item assumed. Sb3pcb4 describes an affordable increase to a voluntary meal contribution. Repeating a practice also produced counterexamples such as H81255 and Saf2jq7. A request for advice in Sb4ut3x and an unmet prerequisite in Satp2to each supplied a path in a single source. Fairness competed with routine in Saiy2tk. These are candidate explanations. None meets the admission criteria for a general rule in this round.

One reader could see the choices while translating. Several comparisons involve a possible alternative supplied by that reader. No independent coding review took place. This was an interactive Codex review with no separate inference API calls, training or per-source timing instrumentation. Keep the reserve closed for a new protocol, including independent review of whether the alternatives and signals are established.

## Reproduce

From the project root, use Python 3.10 or later and the repository Lean toolchain.

```sh
python3 lib/decision-principles/studies/standards-transfer/transfer.py
python3 lib/decision-principles/studies/standards-transfer/transfer.py --case Saiy2tk
python3 lib/decision-principles/studies/standards-transfer/transfer.py --corpus ../paper-copilot/data/decision-corpus
```

The third command additionally verifies the source file hashes, grouping, original and revised queues and selected text digests. All replays verify the frozen inputs and rerun the Lean drivers. Local source review is optional and raw source text stays out of the site.
