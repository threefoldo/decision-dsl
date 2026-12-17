# NarrativeGraph v2.2 · Executable decision programs

**Can one program account for several decisions?** A writer and their mother agreed to attend a weekend show. When tickets fell through, a friend suggested Wednesday. They declined. One possible explanation is that returning a favor mattered more than the drive, but getting back late before an early shift mattered more than the favor. Lean can test this order against both decisions and run it again with a different schedule.

[Design](../../../../design/narrative-graph-v2/DESIGN.md#5-executable-decision-programs) · [Plan](PLAN.md) · [Saved results](summary.json) · [Source preparation](../../../../data_processing/narrative_extraction/README.md) · [Coding-agent tasks](../../../../design/narrative-graph-v2/CODING-AGENTS.md)

## Run a reviewed record

Run these commands from the repository root. Python and the pinned Lean toolchain suffice for the saved examples. The source audit can also check the original corpora separately.

```sh
src=data_processing/narrative_extraction
study=lib/decision-principles/studies/narrative-graph-v2-2
(cd lib/decision-principles && lake build && lake build narrative-graph-v2)
python3 "$src/review.py"
python3 "$study/assemble.py" "$src/v1/records/H100696.1.json" --scope house |
  (cd lib/decision-principles && lake env lean --run studies/narrative-graph-v2-2/Run.lean)
python3 "$study/examples.py" house --source-only
python3 "$study/examples.py" house
```

**H100696.1.** The writer wanted to move and needed to sell the house first. They sold it. The [reviewed record](../../../../data_processing/narrative_extraction/v1/records/H100696.1.json) contains the goal, the requirement and the decision. Keeping the house is a proposed comparison. The first run has no effect information for comparing the options. Both survive. The second adds three [assumptions](scenarios.json). The sale is pending, selling completes it, and keeping the house leaves it unsold. Lean now favors selling because it clears a requirement. Remove any one premise and both options survive again. Whether the writer moved stays unknown.

The [assembler](assemble.py) accepts only structured records matching the supplied [review register](../../../../data_processing/narrative_extraction/v1/review.json). The register is a trusted input. A digest detects changes to an accepted record. It cannot establish the meaning or completeness of a reading. Correct an error in a new release upstream. An inventory mismatch stops assembly, even for a forward run. The inventory never supplies a premise. Each claim projects to one observation with its phase, participant, source span and reporter. If a rival was proposed, the comparison is conditional.

`assemble.py` defaults to `validate` and `requireKnown` access. Use `--assume-offered` to examine the conditional comparison. The named examples display that assumption by default for comparison with the older study. Use `--strict` to require known access. `--source-only` keeps the same comparison and access setting while removing the scenario and optional defaults. It is available for the eight reviewed windows and the separate visit record. The `easter`, `routine` and `dating` examples reuse earlier coding.

## One record, four events

The [Easter visit](../../../../data_processing/narrative_extraction/visit-v1/records/HappyDB-78836.json) is a separate check of the source handoff. The writer planned to stay away because of a six-hour drive each way, changed their mind, went home and reported no regrets. The text names Easter. It gives no priority or shift of attention.

```sh
src=data_processing/narrative_extraction/visit-v1
study=lib/decision-principles/studies/narrative-graph-v2-2
python3 "$study/assemble.py" "$src/records/HappyDB-78836.json" --review "$src/review.json" --scope easter |
  (cd lib/decision-principles && lake env lean --run studies/narrative-graph-v2-2/Run.lean)
python3 "$study/examples.py" visit --source-only
python3 "$study/examples.py" visit
```

Under assumed access the first comparison favors staying away. The [scenario](visit-scenario.json) adds one premise. Going home would fulfill the family gathering expectation described by the [knowledge library](../narrative-graph-v2-1/knowledge.psv). That assumption creates opposing reasons. Lean connects the plan and the later feeling. A priority for seeing family over avoiding travel connects a third event, the trip. A separate hypothesis about a shift of attention connects the reversal. All four links remain conditional. The original observations are identical across these runs.

Use `visit --old-coding` to compare the earlier coding, which treated fulfillment of the expectation as an observation. The [handoff tests](test_assemble.py) check this follow-up separately from the saved pilot statistics.

## Fit once and replay the same program

```sh
study=lib/decision-principles/studies/narrative-graph-v2-2
work=$(mktemp -d)
python3 "$study/examples.py" theater
python3 "$study/examples.py" theater --emit policy --solution 1 > "$work/order.json"
python3 "$study/examples.py" theater --episode 2 --emit forward --policy "$work/order.json" |
  (cd lib/decision-principles && lake env lean --run studies/narrative-graph-v2-2/Run.lean)
python3 "$study/examples.py" theater --episode 2 --emit forward --policy "$work/order.json" --no-default |
  (cd lib/decision-principles && lake env lean --run studies/narrative-graph-v2-2/Run.lean)
```

The policy was fitted retrospectively to both actions. Wednesday alone has two possible orders. The weekend rules out preferring avoidance of the drive to returning the favor. The remaining order is `time_cost > return_favor > travel_burden`. On the weekend B means accept. On Wednesday B means decline and A means attend. The two Wednesday runs above select B and A respectively, with the policy held fixed. Fitting only the weekend cannot establish where the later time cost belongs.

Use `--trace` to see exact requests, proof steps and unanswered event links. `--emit` exports JSON. For another reviewed account, use `assemble.py` with `--review`, `--scope` and `--op`. Optional `--scenarios`, `--defaults` and `--policy` are separate files. For `fit`, list the records in order and use one scope and actor. A scenario must match the record fingerprint. A policy can supply priorities only. The [Lean driver](Run.lean) takes a single JSON request or one per line with `--batch`.

| Operation | Inputs and result |
|---|---|
| `validate` | Check a window and its library. Invalid input is distinct from an unresolved comparison. |
| `forward` | Run a policy on earlier circumstances only. The driver rejects decision events, outcomes, targets and inventories. |
| `assess` | Run the earlier projection and then compare with the record. The grade can be match, contrary, open or unscored. |
| `fit` | Find acyclic orders that select the recorded actions. The empty order is a solution when priorities are unnecessary. No solution means the procedure could not reproduce the record. |
| `explain` | Audit individual events under a policy. Distinguish a selected action from one with supporting evidence. Test additional attention shifts and check reported outcomes separately. |

## What changed the explanation?

The four runs use the same rules and assume the options were offered. Each cell counts sufficient programs. They are different readings of inspected cases. The [earlier inputs](../narrative-graph-v2-1/README.md) remain intact.

| Example | `--old-coding` | `--source-only` | Scenario, `--no-default` | Scenario and schedule default |
|---|---:|---:|---:|---:|
| `house` | 1 | 0 | 1 | 1 |
| `ballot` | 1 | 0 | 1 | 1 |
| `ride` | 1 | 0 | 0 | 0 |
| `theater`, two decisions | 1 | 0 | 0 | 1 |

- The older generic task label could explain selling or registering without using the goal requirement. The new `ballot` scenario explicitly hypothesizes the registration process for that example.
- `ride` leaves searching open. `ride-try` separately adds a chance of obtaining a ride and a willingness to try. The search is favored only with both and an explicit contrast. A ride remains uncertain. `pickup` keeps the friend's action, arrival time and feelings separate.
- `phone` has a purchase and no earlier reason. `friend` has a proposal without the friend's goal. Neither decision supplies its own motivation.
- `easter` connects the initial plan and later feeling, adds a family priority to explain driving, then needs a distinct shift of attention to connect the reversal. `routine` contains an opposing prediction. `dating` loses a distinguishing reason when the earlier condition disappears.

### Schedule default

The [proposed default](defaults.json) assumes that a late finish and a long journey for the same option before an early work start can impose a time cost. Protected recovery time for that option defeats it. A directly supplied cost takes precedence. A stated late finish at the time of refusal stays at disclosure. Knowing it in advance is a separate scenario assumption. The default supplies no preference about whether to go.

Removing early work, the long trip or the assumed late finish has the same effect as removing the default while holding the program fixed. The [knowledge check](knowledge.py) includes an unrelated business trip with renamed options and an exception on the rival. These development controls leave the premise open to domain review. Neither the later ticket shortage nor the friend's proposal follows from this policy.

## Results and limits

[Replay](replay.py) holds the 162 earlier inputs fixed, including 98 primary, 41 stress and 23 source-review windows. Two have no recorded choice. There is no new held-out sample.

| Forward run without fitted priorities | Match | Contrary | Open | Unscored |
|---|---:|---:|---:|---:|
| Assume offered | 30 | 6 | 124 | 2 |
| Require known access | 1 | 0 | 159 | 2 |

- With assumed access, **35 of 160** recorded actions admit a program, five of them requiring priorities. There are 36 policy replays because one action has two witnesses. Two selections compared with the older unopposed-reason check come from hard blocks. A forced choice alone says little about a motive.
- Of those 35 actions, 24 also have an earlier evidential link. Fourteen windows have every event explained, plus one more under an additional attention shift. Changing the answer leaves each fixed forecast unchanged. All 320 controls keeping just the actor, menu, contrast and either answer admit no explanation.
- Among 22 repeated-actor groups covering 45 windows, two have a shared program. Nineteen lack a local direction somewhere and one has an opposing direction. Fitting on the first choice alone yields six policies for the next choice. One matches, one disagrees and four leave the result open.
- The optional default changes no derived steps or decisions on the 162 unchanged inputs. This says nothing about general usefulness on unseen cases.

[Lean](../../DecisionPrinciples/V2/Program.lean) proves that returned programs select every scored action on replay and that a fixed policy ignores changes outside its earlier projection. [Additional checks](Check.lean) compare 2,916 small two-window problems with an independent enumeration of six total orders. This finite comparison covers three directional reasons. It supplies no general completeness proof.

The program compares two options for a single decision maker in each window. The caller declares which windows share an actor and stable priorities. It does not derive a new goal, update beliefs from an earlier outcome or infer the cause of a priority change. Search rejects a step above 4,096 combinations. A solution is a consistent interpretation given the coded premises. The speaker's actual motive can remain unknown.

## Reproduce the checks

```sh
study=lib/decision-principles/studies/narrative-graph-v2-2
(cd lib/decision-principles && lake env lean studies/narrative-graph-v2-2/Check.lean)
python3 data_processing/narrative_extraction/test_review.py
python3 "$study/test_assemble.py"
python3 "$study/test_program.py"
python3 "$study/knowledge.py" --check-default "$study/defaults.json"
python3 "$study/replay.py"
```

The replay checks [summary.json](summary.json) exactly. Use `--new-output` with an absent path for a separate experiment. Keep source review, scenario assumptions and changes to reusable knowledge versioned separately.
