# Reconstructing 100 decisions with shared Lean rules

[Plan](PLAN.md) · [100 reviewed decisions](LEDGER.md) · [Forward traces](traces.jsonl) · [General rules](../../DecisionPrinciples/Evidence.lean) · [Checks](Checks.lean)

**The strongest result is a limit on what can be inferred.** A reason can explain why a person preferred one kind of action and still leave the exact choice open. Start by reporting the smallest contrast the evidence explains.

## What changed when the alternatives changed

In HappyDB 75932 the speaker was trying to get healthy again and ordered water instead of the usual soda. Feeling great came later. The proposed link is that replacing a sugary drink reduces sugar intake. The sugar content and its importance to this person are assumptions.

1. The stated health aim supplies a reason independently of the drink name.
2. The reviewer codes water as an opportunity to reduce exposure and soda as a sensory experience. Lean's `serves` maps `lowerExposure` to health and security. Security lacks independent support.
3. Applying the health criterion to both options selects water. Removing the health evidence leaves the same forward prediction with no credited reason.
4. Add unsweetened tea with the same sugar advantage. Health now selects water **or** tea. Taste, price or habit could distinguish them. The record cannot.

In HappyDB 75443 anger suggests a wish for relief. Singing and the usual response of hiding and crying can both provide relief. Lean keeps both options. A wish to express anger aloud might distinguish them, but singing itself is insufficient evidence for that wish.

In HappyDB 71423 a mother has a favorite singer. General care could motivate many gifts. Matching a known preference distinguishes tickets from an unrelated gift. A recording of the same singer removes that advantage. This distinction recurred in the coworker's game and the aunt's giraffe shirt. The shared rule `recipientTaste → tailoring` requires an independently coded preference. The aunt's case additionally assumes the giver knew about the interest before shopping.

## Results and interpretation

| First comparison | Decisions | What follows |
|---|---:|---|
| Attributed purpose or public argument | 32 | The coded end distinguishes the pair. A purpose can be immediate and leave the deeper motive open. |
| Inferred from context | 33 | A separate cue supports a possible motive under the proposed interpretation. |
| Open | 35 | 24 lacked an independent cue, 9 had no distinguishing route, 2 lacked sufficient comparison information. |

Only **13** source accounts name the contrast used here. Six of those yield a supported distinction. The other **87** comparisons were supplied by the reviewer. Even named contrasts do not prove both actions were feasible. Ten of the 65 supported pairs have several equally ranked ends. In 89 of 100 cases at least one unsupported end would also pick out the observed action. This is why choice agreement cannot grade explanations.

For all 65 positive pairs I deliberately added a third option that could plausibly compete. **59** lost uniqueness for every original leading reason. The original reasons still eliminate the first alternative. The six remaining distinctions are fragile too.

| ID | What preserves uniqueness in the model | What to check |
|---|---|---|
| 79667 | Reserving money preserves an emergency buffer | Would paying the bill avert a more urgent risk? |
| 72966 | Continuing the main game advances completion | Do practice rounds also advance game progress? |
| 73432 | Refurbishment does not fulfill the goal of getting a newer phone | Was improved function the real objective? |
| 72699 | A similar product falls short of the specific childhood wish | Would a close substitute fulfill that wish? |
| 400000746 | A list entry alone treats this champion differently | Were the peer articles actually comparable? |
| 400000800 | Trimming differs from the prior removal | Did the earlier precedent remove just the disputed material? |

The first challenge draft left eight unique results. On review, arranging a later shift can satisfy work obligations and a selective merge can respect article scope. Coding those routes eliminated two apparent advantages. The exercise intentionally stresses weak comparisons. These counts cannot estimate accuracy, actual motives, or the prevalence of a principle.

## How the chain works

Each episode is a row of [data](cases.psv), a [review of the inference](review.psv) and, when applicable, a [third option](challenges.psv). No episode defines its own decision function. The reviewer supplies pre-choice clues, explicitly attributed ends, possible routes and alternatives. A leading `?` marks a proposed comparison. At the route level `?` means missing information, which blocks a distinction. A dash is an empty list.

- `Explanation.suggests` maps circumstances to candidate ends. `serves` maps possible means to ends. These are reusable conjectures. They were developed with these cases in view.
- `hypotheses` combines both paths with attributed purposes. `predict` applies the library's `prioritizeAspects` to the feasible menu for each end separately. Neither function receives the observed choice. Within a supplied route list, an omitted benefit is assumed absent. Incorrect omissions can manufacture contrasts.
- `explain` compares each prediction with the observation using `assess`. `credit` requires a narrowing prediction, adequate comparison information and a sourced observation or attributed reason. `leading` retains tied ends and gives explicit evidence priority. This ordinal policy supplies no probabilities. A broad recorded argument is mapped to an end by the reviewer.
- [Run.lean](Run.lean) removes the evidence, equalizes routes, reverses menu order and changes the observed label for every pair. It then reruns the additional pair and expanded menu for all 65 challenges. [Checks.lean](Checks.lean) reproduces the v1.3 five-item failure, tests the new grade for each possible choice, and exercises forced choices, missing information, contrary evidence, ties and tailored offers. The old raw fit API remains available.
- Lean checks the stated implications. It cannot detect a false paraphrase, a disguised restatement entered as evidence, an invented alternative or a mistaken route assignment. The [ledger](LEDGER.md) gives a rival or question for every case. A reviewer must still decide whether the cue is independent, whether the difference is real and which parts remain conjectural.

## Selection and second reading

This is a retrospective, purposive sample. I reviewed the source accounts and coded the cases as an AI assistant. No human adjudicator or hidden test split was used. The choices were visible during coding. The exact IDs in the case file define the sample.

- [HappyDB](https://github.com/megagonlabs/HappyDB/blob/b9e529e1e639db96871b6fa3250bf8664ba1ff85/happydb/data/original_hm.csv) supplied 80 actions by distinct reporters. I screened 125 short first-person records with IDs from 71000 onward, 25 per search group covering contrasts, explicit decisions, helping, prolonged effort and outings or purchases. I selected individual actions with varied evidence, including sparse accounts. Reporting a happy moment favors positive outcomes.
- [ConvoKit Wikipedia Articles for Deletion](https://convokit.cornell.edu/documentation/wiki-articles-for-deletion-corpus.html) supplied 20 recommendations by distinct editors in distinct discussions. I sampled short vote texts from the first 5,000 utterances beyond discussion ID 100000100. The recommendation comes from the vote label. The editor's stated public justification may differ from private motivation. The eventual article outcome was excluded.
- [sources.rb](sources.rb) verifies both archive checksums, retrieves the selected records and checks source identities and vote labels. Raw passages stay outside the package.
- Local frozen Phi-4 read each account with no Lean results or reviewer tags. [Saved replies](second.jsonl). I reviewed the model output against the sources while preparing the final commentary. This is a second reading, not a blind reliability study. No training occurred.

| Reviewer source grade before comparing options | Phi-4 stated | Phi-4 context | Phi-4 unknown |
|---|---:|---:|---:|
| Stated or argued | 4 | 16 | 14 |
| Context | 1 | 10 | 30 |
| Unknown | 1 | 3 | 21 |

Grades differed on **65** records. In 79667 the model correctly identified emergency savings but labeled the reason unknown despite explicit wording. In 72972 it used an absent colleague and early departure without evidence that either was known when the person chose to work. In 80511 both readings used context but suggested different motives. Grade agreement alone cannot establish agreement about reasons. Automatic acceptance would be premature.

## Replay

From the package root, using the pinned Lean toolchain and Ruby with its CSV library, run the following. The standard replay uses saved second readings, verifies the controls and compares both generated files byte for byte.

```sh
lake build
ruby studies/reconstruction-100/study.rb
```

Use `--write` after intentionally editing study data. To audit sources, set `CORPUS` to the parent of the local directories named in `sources.rb`.

```sh
ruby studies/reconstruction-100/sources.rb "$CORPUS" > /tmp/decision-source-pairs.jsonl
```

The optional model reader and prompt are preserved in the 1.6.0 release archive. This replay uses the saved readings.
