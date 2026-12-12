# What was the person trying to achieve, and why this action?

[100 individual reviews](LEDGER.md) · [Lean rules](../../DecisionPrinciples/Motives.lean) · [Worked examples](Examples.lean) · [Full replay](traces.jsonl) · [Counts](counts.json)

**The same motive often supports different actions.** Keep the intermediate objective in the explanation. Check which alternatives can serve that objective and how a competing concern changes the choice. If the account does not establish the objective, show the missing link.

## Three worked cases

### Coffee after a bad day · HappyDB 29865

The customer had a bad workday, heard more bad news, decided on a coffee treat and went inside to check which doughnuts looked fresh. A coworker offered to pay after the order. The narrator thanked him and reported blushing. This earlier case is outside the 100.

- **Situation to motive.** Emotional strain makes mood repair plausible. Resting at home might also offer relief. Home is an analyst-proposed comparison.
- **Motive to objective.** The customer explicitly wanted a treat. Both shop routes offer a reward. The model of resting at home offers relief through a different route.
- **Objective to action.** The stated wish to inspect the selection can favor going inside if only that route permits inspection. When window access is unknown, both routes survive. If both routes permit inspection, neither has an advantage on this criterion.
- **Unstated reasons.** Browsing might create pleasant anticipation. Talking to staff might provide social contact through either route. Neither was established as a motive. The coworker's unexpected gesture could add surprise, pleasure or embarrassment to the experience. It arrived too late to explain going inside.

The scope of the explanation is the choice of a treat and a conditional account of the route. The actual emotional effect of the offer remains open. [Source pointer and original reconstruction](../../RECONSTRUCTION.md#two-applications) · [Executable comparison](Examples.lean)

### The six-hour drive · HappyDB 78836

The narrator had decided against going home for Easter because the drive would take six hours each way. They went anyway. Having no regrets came later.

The family occasion suggests connection. Maintaining a bond is one possible reason to value it. Avoiding the long drive is a documented competing consideration. Whether in-person presence was essential is unknown.

| Modeled alternatives | Connection first, then avoid travel | Avoid travel first, then connection |
|---|---|---|
| Drive home or stay away | Drive home | Stay away |
| Add a video visit with equivalent contact | Video visit | Video visit |
| Make video unavailable | Drive home | Stay away |

The source supports the original pair. Video is a test proposed by the reviewer. The extra option exposes a missing premise. Was being there in person important, or was remote participation unavailable? The decision by itself cannot answer that question.

### Watching a friend perform · HappyDB 71635

The narrator went to a jazz club to see a friend perform. Seeing the performance explains access. Friendship makes a relational motive plausible, but the account does not mention contact with the performer. The coded menu therefore lacks a path from the venue to maintaining a bond.

[The counterfactual](Examples.lean) adds a possible conversation only at the venue. The venue then wins if contact has priority over avoiding travel. Adding an equivalent remote conversation makes the remote option win under both orders. Neither conversation is recorded. The original case remains unresolved for this motive.

## What the replay found

This is a retrospective extension of the [same purposive sample](../reconstruction-100/README.md), with 80 personal accounts and 20 individual editorial recommendations. The new review considers one proposed deeper signal and one competing criterion per decision. The previous study's third alternatives are included wherever available.

| Result for the proposed motive | Decisions |
|---|---:|
| A source clue for both the immediate objective and the motive, with a modeled path | 55 |
| The proposed clue was assumed or learned later | 34 |
| Possible path, no independent grounding for the intermediate objective | 8 |
| Motive alone favors a different option | 2 |
| No modeled route to that motive | 1 |

Of the 55 linked cases, **12** draw on a distinct additional detail in the same account. **43** rely on one detail interpreted at both levels. Even distinct details in one account do not independently verify a person's psychological state. A clue for priority is a separate issue.

- The broad motive left the full menu open in 24 cases, narrowed it in 29 and selected a single action in two.
- Requiring a path through at least one source-linked objective narrowed the broad result in 17 cases. Six had at least one such objective that selected the observed action uniquely, including the original two. Other objectives could remain tied. This comparison precedes adding pressure.
- When the competing criterion entered the broad comparison, the observed action remained possible in both orders in 14 cases, only with the motive first in 11 and in neither order in 30. A failure under both orders challenges the modeled options, motives or assumptions. It says nothing about the person's rationality.
- The two conflicting readings are informative. In 72972, avoiding stress around a disliked colleague could favor staying home. The colleague's absence was learned later. In 75607, limited income supports restraint while the narrator wanted a reward. The latter priority admits buying a treat or taking free time. Suppressing the conflict would make the choice look better explained than it is.

The model uses binary criteria, two possible priority orders and assumed option features. **92 of the 100 competing criteria are explicit stress tests**. The other eight draw on the account. Even there, the comparative values and ranks are reviewer interpretations. In 87 cases the original comparison option was supplied by the reviewer and every third option was proposed. The sample was used while designing the library. These counts describe sensitivity under those assumptions.

## How Lean reconstructs a choice

1. [Explanation.serves](../../DecisionPrinciples/Evidence.lean) supplies the immediate ends that a route could serve. In the `DecisionDSL.Reconstruction.Motives` namespace, `possibleMotives` and `paths` expand those ends into possible motives for every option.
2. `Clue.candidates` derives a motive separately from a situational signal. Later events and conjectures supply no candidate. `support` checks the link against the evidence for the intermediate objective and preserves the distinction between shared and additional clues.
3. `comparePriorities` searches all routes that can advance the motive. `throughEnds` independently runs each source-linked intermediate objective on the same menu. The route must support that particular end and connect that end to the motive. Two unrelated routes cannot be spliced together.
4. `possibleWinners` applies the library's `prioritizeAspects`. A favorable unknown value for one contender and unfavorable values for rivals test whether that contender can win in any completion. This assumes missing values can vary independently. A surviving action may depend on an unverified completion. Unlisted features inside a supplied route list are treated as absent. A fully unknown route list is handled separately.
5. `Motives.reconstruct` checks the observation after generating the predictions. It preserves conflicts. `fit` measures discrimination. A supported path can coexist with an open fit, including a forced choice. No weights, probabilities or case-specific decision functions are used.

[Checks.lean](Checks.lean) compares possible winners against exhaustive completion of all 729 two-criterion tables on three actions. Other checks cover unsupported, late and mismatched evidence, invalid observations, unavailable options and changes to the observed label. [Run.lean](Run.lean) also reverses menu order and removes the proposed clue. The checks validate execution under the coding. The semantic links are hypotheses authored for review.

## Provenance and replay

The review is AI-assisted with no human adjudication or training. I read the original accounts before coding [context.psv](context.psv). Columns record source ID, signal, evidence basis, detail, competing criterion, origin, and a string of values in observed / comparison / challenge order. The values y, n and ? mean satisfies, fails or unknown. Prior option features and evidence are in [cases.psv](../reconstruction-100/cases.psv) and [challenges.psv](../reconstruction-100/challenges.psv).

A frozen local Phi-4 read each original passage and the proposed motive without the Lean results. It returned 95 unclear judgments, four cues and one objection. Its outputs are skeptical prompts for review. For example, in 72972 it treats avoiding the colleague as evidence even though the person went to work and discovered the absence later. This pass is neither a validation set nor a human assessment. [Saved readings](critique.jsonl)

From the package root, replay the checks and compare all generated files byte for byte.

```sh
lake build
lake env lean studies/motives-100/Checks.lean
lake env lean studies/motives-100/Examples.lean
ruby studies/motives-100/study.rb
```

Use `--write` to regenerate after intentional data changes. The standard replay uses the saved responses. The optional model critic and prompt are preserved in the 1.6.0 release archive.
