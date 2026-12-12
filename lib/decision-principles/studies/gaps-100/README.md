# Discovering missing reasons

**When several actions could serve the same goal, what else would the person have to value for one to stand out?** The Lean search returns candidate differences, rival predictions and questions to check against the source. It assigns no confidence to the person's private motive.

[Plan](PLAN.md) · [Case ledger](LEDGER.md) · [Recurring hypotheses](RULES.md) · [20 additional comparisons](ADDITIONAL.md) · [Lean API](../../DecisionPrinciples/Gaps.lean) · [Results](counts.json)

## Why a good fit can be misleading

HappyDB 83209 reports getting up early to see the sunrise at the beach. The original review supplied two comparisons, going later or watching from a nearby hill. The purpose rules out going later.

1. The first coding gives both early options access to the sunrise. Only the beach gets a sensory experience in that coding.
2. The search finds four explanations favoring the beach. They link pleasure or relief to pursuing an interest, regulating mood or avoiding harm. They all depend on the **same omission**.
3. Give the hill the same opportunity for sensory enjoyment. All four explanations now leave both locations open.
4. The missing question is what the beach offered this person that the hill could not. A love of the ocean, an unobstructed view or simply living closer would require evidence. The narrator's later delight cannot establish an earlier expectation.

The same problem appears in editor recommendation 400000933. A cited biography might satisfy the editor's standards as either a standalone page or part of a collection. Granting that possibility to the collection removes two apparent advantages for retaining a separate page. The stated eligibility argument does not resolve the format question.

## Search and checks

The study reuses the [100 retrospective reviews](../reconstruction-100/README.md), including 65 proposed third options. The 1.5 study considered one proposed deeper signal per decision. This study starts at **each** source-linked immediate objective. The counts answer different questions.

| Starting point | Decisions |
|---|---:|
| At least one objective leaves a tie | 71 |
| No source-linked objective in the coding | 24 |
| Missing information about the comparison | 2 |
| All tested objectives already give a unique result | 3 |

On 43 of the 71 tied decisions at least one additional library path uniquely selects the recorded action. On 37 at least one favors a rival. In **24 both happen**. For example, an angry person sang outside instead of crying in private. Both routes could offer relief. The library can propose recognition for expression and security for withdrawal. The passage establishes neither an audience nor a safety concern. The candidate generator has exposed assumptions, not established either intention.

### How the engine works

- `Gaps.discover` takes a feasible menu, coded evidence and optional proposed differences. It never receives the observed choice. It derives objectives from the source coding and filters the menu for each objective. A missing objective permits questions only. Missing route information blocks comparison. A forced choice supplies no preference evidence.
- On a tie, `enumerate` constructs possible additional criteria from distinct end and motive pairs produced by `Motives.paths`. It also tests supplied probes. `contrast` calls `possibleWinners` in both directions. The original menu order is reversed as a control in [Run.lean](Run.lean). Unknown feature values stay open. An omitted route in a supplied list is a modeling assumption.
- Only then does `Gaps.check` inspect the recorded action. It distinguishes a unique match, partial narrowing, contradiction, an uninformative result and a choice outside the original comparison. Reversing a preference is a diagnostic. Only the forward direction enters recurrence screening.
- The screen groups by primary objective and proposed end/motive pair or reviewed feature. It counts one occurrence per decision. Two unique selections on distinct discovery decisions flag a hypothesis for review. This heuristic confers no evidence of validity. Equivalent effects across several motive names can inflate the number of hypotheses.
- The split takes every third existing row for replay, giving 67 discovery and 33 replay decisions. The full sample was seen before this experiment. Replay is a check for reuse, not a blind prediction benchmark. The earlier options, including the 87 analyst-proposed first contrasts, remain assumptions.

Of 262 tested combinations, 18 met the recurrence threshold. Twelve had no applicable occurrence on a tied replay menu. The remaining six matched only two distinct decisions. Both [rival changes](stress.psv) described above were proposed during review. **All six matches became ties.** None merits promotion to an accepted behavioral rule. [Every test and reverse result](traces.jsonl) · [All combinations and stress results](rules.json)

### A new conditional candidate

The channel of interaction is a recurring missing distinction. In 78836, 71958 and 74323, in-person and remote alternatives could both provide contact. The hypothesis is that **when physical presence matters, prefer an otherwise suitable option that lets the people share a place**. A desire for contact alone is insufficient. The early representations gave both options the same general contact feature.

[Modalities.lean](Modalities.lean) is a separate candidate with explicit [channel assumptions](interaction.psv). It distinguishes three of seven connection comparisons. All three are discovery cases with proposed remote substitutes. Four remain tied, including the replay case in which a birthday dinner and a show offer presence equally. This candidate remains experimental.

Two additional HappyDB accounts illustrate its limits. In 45651, a first in-person meeting followed online contact with coworkers. Continued online contact is a hypothetical contrast. The source supplies no explicit preference. In 110046, the speaker missed a partner and used video because a weeknight meeting was unavailable. Removing the unavailable visit leaves a forced choice within that pair. An unavailable visit and an available but unwanted visit have different implications.

### Automated counterexamples

For each library path selecting one survivor, `Gaps.challenges` identifies the routes that supply the decisive benefit and tests adding one such route to one tied rival at a time. It records which changes restore a tie, including challenges to predictions that favor a rival. Copying a route is a sensitivity check, and can be unrealistic. The two reviewed changes in `stress.psv` are also generated automatically. The runner separately rebuilds each modified menu and checks that the predictions agree.

## What the frozen model contributed

Local Phi-4 saw only the option labels in hash order and then reversed, with a fixed [catalog of 13 distinctions](mechanisms.psv). It received no source account, recorded label or Lean result. Labels were derived retrospectively and may still contain clues. No weights were trained.

Only well-formed, order-consistent differences with at least one yes and one no reached replay. The model sometimes returned more features than requested or malformed values. The parser checks each feature separately, retains valid entries and records rejection reasons. Of 42 stable proposals, review found 11 plausible, 18 unsupported, nine unclear and four reversed. In particular, two readings could both mistake remote communication for physical presence. [Audit and rationale](review.psv) · [Raw model answers](proposals.jsonl)

The separate check used 20 additional personal accounts with explicit contrasts from [HappyDB](https://github.com/megagonlabs/HappyDB/blob/b9e529e1e639db96871b6fa3250bf8664ba1ff85/happydb/data/original_hm.csv). I screened 47 short reports from IDs 40000–65000 mentioning alternatives and excluded earlier reporters. The 20 purposively selected actions and comparison labels were coded before inspecting the new model results. Two additional interaction checks above were selected separately. The same frozen model proposed 19 directional differences on the 20 pairs. Six agreed with the 15 differences in the reviewer coding. These are comparisons with AI-authored judgments, without human adjudication. The additional pairs test feature extraction only. Empty route lists in this diagnostic carry no claim about each person's actual uses or preferences.

For instance, two people walked rather than riding. One wanted exercise, the other cited pleasant weather. Convenience could favor transit in either case. Extracting a correct difference still cannot tell us whether the person valued or welcomed the extra effort.

## Reproduce

From the versioned package root, using the pinned Lean toolchain and Ruby, run the following. The standard replay checks [input hashes](pins.json), consumes the saved replies and verifies generated artifacts byte for byte.

```sh
lake build
lake env lean studies/gaps-100/Checks.lean
lake env lean studies/gaps-100/Modalities.lean
ruby studies/gaps-100/study.rb
```

Use `--write` on the study command only to regenerate the outputs after deliberate study changes. To review the original source keys, use the [previous source verifier](../reconstruction-100/sources.rb) and run `ruby studies/gaps-100/sources.rb "$HAPPYDB_CSV"` with the path to the pinned original CSV. Raw passages remain external.

The optional repeat requires local Ollama with the digest in [propose.rb](propose.rb). Responses can vary by runtime. Run from the study directory, keeping fresh replies separate from the saved audit.

```sh
ruby propose.rb > /tmp/gap-replies.jsonl
ruby -r ./search -e 'puts additional.map { |r| r.slice(:id,:labels) }.to_json' > /tmp/extra-options.json
ruby propose.rb /tmp/extra-options.json > /tmp/extra-replies.jsonl
```
