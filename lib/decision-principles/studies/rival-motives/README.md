# One action, several motives

The [study plan](PLAN.md) tests what the same behavior can and cannot establish. Staying home alone can avoid one person, protect time for rest or keep a prior agreement. The observed action alone cannot tell us which of these mattered.

## Source and scope

The original [local search](../../../../data_processing/experiments/local-choice-search/README.md) supplied six accounts, HappyDB 122244 and Scruples audzqv, aczj05, aed9lq, axm5jc and aecete. We used the initial plan and the subsequent direct question in aecete as two decision points with separate evidence. The second decision uses source ID aecete and case key Saecete2.

Three selected Scruples development accounts, 9y2das, aobnte and aav0l0, add a break from liked companions, an early departure and a conflict with a previous promise. We searched unused HappyDB development groups for fatigue and outings. Of five hits, three describe a decision. H45676 concerns a hypothetical second outing and H32181 reports the absence of fatigue afterward. The extra searches and examples were selected after inspecting accounts. No reserved groups were used. No new model training or independent reader review took place.

See sources.psv for source digests and splits. The raw text stays local. cases.psv contains the problem, scope and baseline coding. plans.psv records opportunities, with ? marking an unknown. clues.psv separates reported considerations, contemporaneous context, other speakers and later information. answers.psv is read separately. Source descriptions are paraphrases. The 13 decisions from 12 accounts are development examples.

## How to follow a decision

1. The CaseTrace driver runs the earlier goal comparison and the earlier channel test. The goal comparison assumes a feasible menu. The channel test represents physical presence through the communication channel. This loses information when two people are physically together but exchange messages.
2. [RivalMotives](../../DecisionPrinciples/RivalMotives.lean) tests each pure motive separately. Physical company, a focal person’s presence, communication channel, rest and earlier commitments can vary independently where consistent. The focal person may differ from the contact partner. A pause refers to stopping the current activity. No assumption is made that rest or time alone restores someone’s mood.
3. An option selects itself under a motive only when it meets the requirement and the rival does not. Unknowns are retained by Motives.possibleWinners. The sameChoice output lists every strict match to each option before scoring, even for motives with no source support.
4. Only reported considerations or context at the relevant time can support a motive. A contextual association such as fatigue suggesting a break is a hypothesis. Other speakers and later outcomes have no credit. Clues repeated for the same reason contribute one direction. If supported directions disagree, neither side wins. Unconfirmed access keeps the primary comparison open.
5. Remove one clue at a time, hide all stated reasons and rerun under assumed access. Lean reports missing feature values that would make a motive distinguish an option. Only scoring compares the answer to the prediction. Controls change the answer, reverse and rename options, equalize features, remove all evidence, move clues to a later time and block one action.
6. probes.psv supplies the same hypothetical menus across decisions. Lean compares all 28 pairs of eight hypotheses. The main report focuses on the six pairs among solitude, avoidance, recovery and commitment. X and Y are probe keys, independent of A and B on each real decision.

## Findings

| Evidence policy | Recorded only | Rival only | Open |
| --- | ---: | ---: | ---: |
| Verified access and eligible clues | 6 | 0 | 7 |
| Hide reported reasons | 4 | 1 | 8 |
| Assume access | 8 | 1 | 4 |

Three recorded actions fit more than one pure motive under assumed access. In H122244 the actor reported wanting private space. Later arguments cannot establish a prior wish to avoid the parents. In Saudzqv the writer described mistreatment and specifically objected to spending time with one person. In S9y2das the writer liked the companions but needed a break. In the other ten decisions the absence of multiple strict matches can reflect incomplete facts.

Five of the six core pairs predict opposite choices on at least one hypothetical menu. Solitude and avoidance have a structural overlap. Being physically alone excludes the focal person, which Lean proves in solitudeImpliesSeparation. Welcoming someone else could rule out a strict solitude requirement. Picking solitude there fits both. Joining a group that includes the focal person when an otherwise identical gathering excludes them would count against strict avoidance. Neither observation establishes a unique real motive. A person may have several goals, and no hypothetical responses were collected.

## Reproduce from the repository root

```sh
(cd lib/decision-principles && lake build)
python3 lib/decision-principles/studies/rival-motives/replay.py
python3 lib/decision-principles/studies/rival-motives/replay.py --case H122244
python3 lib/decision-principles/studies/rival-motives/replay.py --corpus ../paper-copilot/data/decision-corpus
```

The full replay runs Check.lean and the control comparisons, compares saved results.json, diagnostics.json and counts.json, and validates the inputs.sha256 manifest. The last command also verifies the source archives, the 14 source text hashes including the two exclusions and the HappyDB screen. The Scruples cases were deliberately selected.
