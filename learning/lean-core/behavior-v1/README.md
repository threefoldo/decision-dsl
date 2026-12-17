# When does a reason justify a choice?

**DecisionDSL behavioral review · version 1 · 14 December 2026**

[Core model](../README.md) · [Try case 15830](15830.ipynb) · [Twelve source reviews](EVIDENCE.md) · [Lean proofs and controls](Checks.lean) · [Computed results](summary.json) · [Replay](#replay)

A writer required a divorce to be final before dating. The program favored waiting. I removed the requirement and the program **still favored waiting**. The same passage had also supplied a second code, a goal of security. That path survived on its own. The unchanged answer concealed how much interpretation had gone into it.

Three questions determine what such a result means.

| Question | What would justify the inference? | What the current code does |
| --- | --- | --- |
| Is a condition binding? | The actor makes it necessary for this action, at this time. A known violation rules out the action. | An actual exclusion survives all later soft preferences. In the combined comparison a failed check supplies one competing reason. |
| Does a goal favor an action? | Apply the same success criterion to every feasible option. Check the actor's expectations and any priority over competing ends. | A coded route can favor an action without a report that the actor expects it to work. The separate effectiveness test can leave those effects unknown. |
| Does agreement support an explanation? | Trace the reason to the right speaker and time, expose missing premises, and test plausible rivals. | A matching goal can earn credit even when a rival goal supports the opposite choice. In the donation study, a chain can supply a direction while listing unmet premises. |

**Recommendation.** Scale up the search for candidate explanations. Keep three findings separate in every result. Which actions survive? Which premises does the source support? Why would this reason outrank its rivals?

In this review a **direction** means that one rule or reasoning chain keeps just one action. Several chains can point in the same direction. A conflict remains when opposing directions survive any applicable priorities. No direction means that no qualifying reason distinguished the actions. Both situations leave the choice open, for different reasons.

The [nine public proofs](Checks.lean) use only the logical axioms already identified in the [core review](../README.md#what-counts-as-an-axiom). The behavioral assumptions enter through the definitions and the coded inputs. The proofs let us trace their consequences.

## 1. What makes a requirement binding?

Suppose the actor says they will act **only if** a condition holds. This makes the condition necessary. Its satisfaction merely permits action. Compare that with a practice of acting **whenever** the condition holds, which adds a positive reason to act.

For the menu *act now or wait*, [preservesPrerequisite](../../../lib/decision-principles/DecisionPrinciples/Requirement.lean#L51) assumes that waiting preserves the condition. Checking a condition that is required and known to be unmet favors waiting. Unknown, completed or mutually contradictory verification reports do not settle the choice. The [verification proof](Checks.lean#L22) checks all eight combinations of three signals on that pair.

Now add a routine favoring action. This is an authored control, with no recorded answer.

| Rule composition | Surviving actions |
| --- | --- |
| Keep both reasons without an order | Act, wait |
| Give the check priority | Wait |
| Give the routine priority | Act |
| First exclude the known violation, then apply the routine | Wait |

[Standards](../../../lib/decision-principles/DecisionPrinciples/Standards.lean#L71) generates the checking reason. [Priority](../../../lib/decision-principles/DecisionPrinciples/Priority.lean#L54) can rank another reason ahead of it. Once a hard filter has removed an action, [no sequence of soft preferences can restore it](Checks.lean#L42).

In [Satp2to](EVIDENCE.md#satp2to), either the requirement alone or the coded security goal alone selects waiting. Even marking the check as passed leaves security pointing to waiting if its coding stays fixed. Removing both leaves no reason. The source explicitly supports the timing condition. Treating security as a separate stated purpose overstates what the writer said.

**Review practice.** Record the condition, the evidence that it is binding, its current status and the effect of deferral separately. When testing dependence on one passage, remove all the claims derived from it together as well as individually.

## 2. When does a goal warrant a preference?

A route says an action **could** serve an end. To test whether the actor expected it to work, [Effectiveness.fixed](../../../lib/decision-principles/DecisionPrinciples/Effectiveness.lean#L18) can count the actor's expectations alone or also count effects that follow directly from the plan. A later outcome and a third party's view leave the expectation unknown in both readings.

For one goal on a binary menu with no other reasons, [Lean checks every goal and evidence combination](Checks.lean#L93). A completion fills in each unknown effect as a success or a failure. One action wins alone under every completion exactly when success is fixed for it and failure is fixed for its rival. The 3,888 combinations test the rule across 24 ends, nine evidence codes on each side and two interpretations of plan details.

### What happens when reasons compete?

Eleven of the 67 development menus had opposing reasons before any priorities were applied. For each goal, the study applies [the same success criterion to both actions](../../../lib/decision-principles/studies/effectiveness/effects.psv). I varied which effects counted as known and whether the actor's priorities were retained. Each cell counts cases with one action winning alone across all compatible assignments of effects and priority orders.

| Effects accepted as fixed | Admissible priority claims retained | Priority claims removed |
| --- | ---: | ---: |
| Actor's reported expectations | 0 of 11 | 0 of 11 |
| Also include direct plan details | **1 of 11** | 0 of 11 |

The one case was [Sagdkvu](EVIDENCE.md#sagdkvu). Skipping long calls protects study hours. It does not guarantee a better grade. The writer also placed work first. Both premises mattered. [Sa7kj8e](EVIDENCE.md#sa7kj8e) shows the complementary failure. An explicit priority for safety leaves open whether a gentler response would also have worked.

An [eligible order](Checks.lean#L98) needs both reasons to distinguish actions and an appropriate speaker and scope code. Changing the expected effects can therefore make an order inapplicable. A reason the actor mentioned explicitly does not automatically outrank a contextual reason.

## 3. What counts as sufficient evidence?

### Goal credit can support either answer

For two distinct feasible actions and a valid answer, [the credit theorem](Checks.lean#L220) gives an exact equivalence. With nonblank source and passage references, there is a leading goal just when at least one stated or cue-supported goal predicts that answer alone. Other goals can favor its rival. [Changing the references to other nonblank strings](Checks.lean#L121) cannot change the grade with the codes fixed. The reader must verify what each reference means.

I reran all 67 menus with each answer key as a software control. None had a separate motive signal. The first three columns below describe the goal comparison. The last column includes the standards and priorities as well.

| Goal comparison | Menus | Keys with a leading goal | Combined comparison |
| --- | ---: | ---: | --- |
| Open | 28 | Neither | 22 without a reason, 6 single |
| Single | 31 | One | 28 single, 3 conflicts |
| Conflict | 8 | Both | 6 conflicts, 2 single |

In [H106151](EVIDENCE.md#h106151), the recorded choice earns credit for income. Scoring the alternative earns credit for relief. The source supplies no ordering. In [Saiy2tk](EVIDENCE.md#saiy2tk), the goal comparison alone favors stopping contact. The competing interpretations of a past practice and a shared burden keep the combined comparison open.

### A candidate can still lack premises

The donation reconstruction uses [a different test](../../../lib/decision-principles/DecisionPrinciples/Abduction.lean#L85). [Lean proves](Checks.lean#L164) that a key enters the list of directions if a chain has at least one anchor and keeps only that key. The number of gaps can affect ordering but cannot remove that chain's direction.

| Evidence window in 211 development conversations | No direction | One side | Both sides | Directional chains | With no listed gaps |
| --- | ---: | ---: | ---: | ---: | ---: |
| Before disclosure | 123 | 76 | 12 | 104 | 0 |
| Including reasons at disclosure | 92 | 93 | 26 | 164 | 0 |

The second window includes the first. The 164 paths are spread over 119 conversations. Of those paths, 33 list one missing premise, 69 list two and 62 list three. These counts apply to the original reconstruction before adding the separate standards.

This is partly a property of the dictionary. [Seven of eight templates always list a gap](Checks.lean#L141). Only the help template can clear all its listed premises. It requires a personal helping aim, evidence of impact through pooling or effectiveness, and evidence of delivery through effectiveness or confidence. A blocker, lack of a route or a competing priority can still matter. An empty gap list would not establish the actor's actual motive.

### How much work does acknowledging need do?

The same fact, `need`, can anchor the [help hypothesis](../../../lib/decision-principles/DecisionPrinciples/Abduction.lean#L35) and supply a [valued benefit](../../../lib/decision-principles/DecisionPrinciples/Standards.lean#L55) to the second test. The [control](Checks.lean#L250) shows that this fact alone can give the help path a direction while leaving all three gaps. The standards test needs something more. Removing this fact at its source recomputes both tests, keeping explicit helping aims and all other inputs intact.

| Conversations with any path toward giving | Original | Remove only `need` |
| --- | ---: | ---: |
| Before disclosure, reconstruction | 71 | 4 |
| Before disclosure, standards | 9 | 9 |
| Before disclosure, either test | **78** | **13** |
| Including disclosure, either test | 87 | 29 |

Each row uses the same 211 conversations. The two tests can overlap. Before disclosure the separate standards included 9 menus favoring giving in both runs, even though removing need also removed 69 inherited benefit signals. In the combined result, 53 comparisons lost their only direction and 12 lost the giving side of a conflict. This measures how much the program depends on one input. The actual donations are unchanged.

### When a check and a benefit compete

In the second window, five conversations had a direction from both the verification chain and the trust standard, six from the chain alone, one from the standard alone and 199 from neither. The six with a directional trust standard all favored giving zero now under that standard. In the table, waiting means giving zero now and entails no later commitment. The combined study collects the union of directions. It applies no hard veto.

| Combined result | Cases with a directional trust standard | Remove `need` | Remove the requirement codes |
| --- | --- | --- | --- |
| Both sides | [1215](EVIDENCE.md#1215), [15830](EVIDENCE.md#15830) | Wait only | Give only |
| Both sides | [18311](EVIDENCE.md#18311) | Wait only | Both sides |
| Wait only | [4894](EVIDENCE.md#4894), [18036](EVIDENCE.md#18036) | Wait only | No direction |
| Wait only | [7660](EVIDENCE.md#7660) | Wait only | Wait only |

Each removal starts from the original coding. The requirement control removes `verifyFirst` and `checkRequired` wherever supplied, keeping the separately coded status signal. In 18311 another possible use for the funds still favors waiting. In 7660 distrust does. In [3936](EVIDENCE.md#3936), outside these six, the first chat response and the donation field disagree. Keep both records.

## What changes when evidence is removed?

Each row starts again from the original 67 binary menus. Counts refer to the combined [Priority comparison](../../../lib/decision-principles/studies/priority-transfer/README.md). A conflict has opposing reasons. A menu without a reason has none that distinguish the actions. Both retain both actions.

| Input omitted | Single | Conflict | No reason | Original conflicts now single |
| --- | ---: | ---: | ---: | ---: |
| Nothing | 36 | 9 | 22 | — |
| Situation cues | 34 | 2 | 31 | 7 |
| Stated goals | 29 | 6 | 32 | 3 |
| Both goal sources | 15 | 1 | 51 | 4 |
| Standards | 33 | 6 | 28 | 3 |
| Priority claims | 34 | 11 | 22 | 0 |
| All of the above | 0 | 0 | 67 | 0 |

Deleting cues made seven conflicts look decisive by removing an opposing reason. Removing stated goals even reversed one original single result, in Sagdkvu. These interventions hold the rest of the coding fixed. They cannot tell us what someone would do in a different situation.

## How to report an explanation

For [15830](EVIDENCE.md#15830), the strongest source-supported account is short. The recipient said they required research before donating and lacked the time that day. That statement explains the refusal **at disclosure**. Before the refusal, the recipient had expressed a desire to investigate. Whether it was already a firm condition remains open. Expressing concern for children supports considering a helping motive. It leaves the person's intention to give from this payment unknown.

For a larger run, keep the same distinctions visible. Identify the actor and time of each premise. Show which alternatives came from the source, which effects remain unknown and which competing paths survive. When an explanation depends on treating a condition as binding or giving one goal priority, cite the evidence for that step or mark it as an assumption.

## Scope and replay limits

This is a retrospective review of the [experimental snapshot](../../../releases/decision-principles/experimental-20261214/README.md). Of the 67 menus, 34 had both actions in the account and 33 included an assumed comparison. There were 20 single results in the first group and 16 in the second. No inference about population accuracy follows. The 11 effect reviews were selected for conflict. The 211 donation cases have the exact cohort label `development`. Earlier rounds, misses and reserved groups are outside that calculation. I selected five narratives, the six directional trust cases and one change of response for close reading. The choices were visible. These checks do not substitute for independent coding.

## Replay

Run from the repository root with Python 3.12 and the installed Lean 4.36.0 toolchain. The [script](behavior.py) verifies [input hashes](inputs.sha256), builds the archived engine in a temporary directory, runs the Lean checks and compares original traces and totals. No text model or corpus is needed for the standard replay.

```sh
review=learning/lean-core/behavior-v1
python3 "$review/behavior.py"
python3 "$review/behavior.py" --case Satp2to
python3 "$review/behavior.py" --case 3936
```

To verify the local source archives and passage locations for the twelve close readings, add the corpus path. The check validates identities, speaker roles and recorded fields. Reading the passages remains a separate task.

```sh
python3 learning/lean-core/behavior-v1/behavior.py --corpus ../paper-copilot/data/decision-corpus
```
