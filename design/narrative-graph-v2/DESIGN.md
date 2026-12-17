# DecisionDSL v2 — Universal NarrativeGraph Architecture

**Experimental v2.2 · 17 December 2026**

[Source review](../../data_processing/narrative_extraction/README.md) · [Executable decisions](#5-executable-decision-programs) · [Run a program](../../lib/decision-principles/studies/narrative-graph-v2-2/README.md) · [Coding-agent workflow](CODING-AGENTS.md)

[V2.lean](../../lib/decision-principles/DecisionPrinciples/V2.lean) · [NarrativeGraph.lean](../../lib/decision-principles/DecisionPrinciples/V2/NarrativeGraph.lean) · [Native runner](../../lib/decision-principles/DecisionPrinciples/V2/Runner.lean) · [Study runner](../../lib/decision-principles/studies/narrative-graph-v2/Run.lean) · [v2.1 replay and findings](../../lib/decision-principles/studies/narrative-graph-v2-1/README.md) · [20-case experiment](../../lib/decision-principles/studies/narrative-graph-v2/README.md) · [Source extraction skill](../../.claude/skills/narrative-extract/SKILL.md)

## 1. Reconstruct the story

**The choice is part of the story.** A person can make a plan, change their mind, act and later describe the result. Take all of those events as given when the source reports them. Ask how the facts could fit together under one consistent account of the person's decisions and behavior.

**One logically coherent interpretation is enough.** Several accounts may fit the same facts. A successful reconstruction establishes what follows if its premises hold. The person's actual motives may remain unknown.

The goal is to **turn decision-making into programming**. An LLM can often tell a persuasive story, but the prose alone leaves the inference steps hidden and gives us no verified procedure to run again. The reusable result of this work is a library of universal reasoning rules verified in Lean, together with world and domain knowledge that supplies their premises. On a new case we should be able to change the facts, run the library and inspect how it reached an explanation.

### Extraction ends before graph construction

**NarrativeGraph starts with a reviewed record.** A sound derivation can carry an extraction error all the way to a persuasive explanation. Neither a match with the decision nor a Lean proof can establish that the reader understood the source. If an event, fact, actor or time was recorded incorrectly, return to the original and release a corrected record upstream. Keep the earlier version and its results.

```text
Source preparation
  raw account + supplied actor, window and menu
      → candidate claims with source spans
      → independent inventory check and source review
      → versioned source record and separate review register

NarrativeGraph
  reviewed record → validated observations
  observations + scenario settings + reusable knowledge → Lean reasoning program
  earlier observations + frozen program → surviving options
  recorded events + program traces → conditional explanation and open questions
```

- **[Source preparation](../../data_processing/narrative_extraction/README.md)** owns the raw text, segmentation, actor, reporter, option origins, timing, missing information and evidence. A frozen model may supply candidate claims when structured data is unavailable. The reader receives no knowledge library, expected event list or graph results. Independently compare all claims and reported events with the source. A checksum protects the reviewed version. It cannot tell whether a sentence entails a claim.
- **[Assembly](../../lib/decision-principles/studies/narrative-graph-v2-2/assemble.py)** consumes the structured record and the separate review register. It never loads raw text or a model. Missing approval, changed content or a different event inventory fails the whole input before constructing a graph. Each claim maps once with its reporter, subject, source span and time. The inventory only checks occurrences. It cannot supply a missing one.
- **[Execution](../../lib/decision-principles/studies/narrative-graph-v2-2/README.md)** can add clearly labeled hypothetical premises in a separate scenario. They are bound to that exact record version. A goal, access claim or event cannot be patched into the source through the scenario. If the record is faithful but sparse, report the gap. Changing an assumption tests a different interpretation of the same facts.

Existing coded studies can replay their frozen inputs directly. The older event audit can display disagreements for diagnosis. A disagreement in a new extraction must be resolved upstream before its record is released. The original JSON fields `story` and `storyFact` still denote the account and observations.

### What counts as an interpretation

1. **Load the account.** Preserve the actor and timing of each reviewed fact, including reported choices, stated reasons, changes of plan and later outcomes. Distinguish alternatives mentioned in the source from those added for comparison.
2. **Derive reasons for every option.** Apply the same Lean rules to the circumstances and reusable knowledge. Keep reasons on both sides of a tradeoff. An action can tell us what needs explaining, but inferring a preference solely from that action and then citing it as the explanation would be circular.
3. **Connect the events.** Trace each decision and behavior to its premises through named rules. Account for all the facts together, including facts that count against the chosen action. Explain how a later outcome fits without using it as an earlier cause. Identify any fact that remains unconnected.
4. **Expose missing premises.** If a link needs an assumption, state it as a hypothesis and show what the rules derive with and without it. Check that the assumptions can hold together across the story and respect the source. If no coherent chain is available, report the open event and the missing link.

Reconstruction and prediction answer different questions. Reconstruction asks how the observed sequence could make sense. A forward test withholds the decision and later outcomes, freezes the result and then scores it against the choice. Changing the recorded choice may change the reconstruction and the score. It must leave the earlier reasons and forward result unchanged. An unranked tie can admit a complete reconstruction under additional explicit assumptions.

### The Easter visit

In [HappyDB 78836](../../lib/decision-principles/studies/narrative-graph-v2/CASES.md#happydb-78836--happydb-family-holiday), visiting family for Easter meant driving six hours each way. The writer initially planned to stay away because of the drive, then changed their mind and went home. They gave no reason for the reversal and later reported no regrets.

In the [reviewed source record](../../data_processing/narrative_extraction/visit-v1/records/HappyDB-78836.json), the reader names the holiday and records the trip. The [executable comparison](../../lib/decision-principles/studies/narrative-graph-v2-2/README.md#one-record-four-events) treats fulfillment of a family expectation as a separate assumption. With only the observations and offered options, the drive weighs against going. The comparison below includes the additional assumption.

| Event | How the rules connect it | Evidence or assumption |
|---|---|---|
| Plan to stay away | Long travel imposes a burden. Staying away avoids it. `u_cost_deters` supplies a reason for the plan and `u_connect_initial_plan` links it to the record. | The writer explicitly cited the drive. |
| Change of mind | The knowledge base treats Easter as a family holiday with an expectation of gathering in person. Driving home meets it. This supplies a possible reason to go. `u_connect_reversal` links that reason to the change. | **Hypothesis** (`salience_shift`). The writer began to focus on being with family. |
| Drive home | `u_competing_forces` keeps the family visit and travel burden in tension. `u_connect_action_precedence` links the visit to the action. | **Hypothesis** (`outweighs`). Gathering in person mattered more than avoiding the drive. |
| No regrets | `u_connect_outcome` finds the later feeling consistent with the reason to visit. | The writer reported this feeling after the trip. It cannot establish the earlier motive. |

**One possible reading.** The long drive put the writer off at first. When the writer thought about spending Easter with family, being there may have mattered more than the hours on the road. The writer went home and later reported no regrets.

Without hypotheses, Lean connects the initial plan and later feeling. Adding only `salience_shift` explains the reversal but leaves the action open. Adding only `outweighs` explains the action but leaves the reversal open. Together they connect all four events. The holiday expectation can transfer to another story in the same cultural context. The assumptions about this writer stay with this interpretation.

Lean's `interpret` proposes these same two hypotheses when given the story without supplied assumptions. To inspect their effect, replay the case from the repository root with the hypotheses switched off and then on.

```sh
(cd lib/decision-principles && lake build narrative-graph-v2)
python3 lib/decision-principles/studies/narrative-graph-v2/evaluate.py --case HappyDB-78836
python3 lib/decision-principles/studies/narrative-graph-v2/evaluate.py --case HappyDB-78836 --bridges
```

## 2. Reusable rules, knowledge and story facts

The event engine described here is the v2.1 baseline. [Section 5](#5-executable-decision-programs) describes the more restrictive executable program interface and its additional operations.

In a flat option table, mapping `occasion = Easter` directly to `values_in_person = true` would hide the holiday expectation, the way the visit fulfills it and the assumption about the writer's priorities. Different translators might encode that same leap as duty, a preference for meeting in person or a goal of keeping in touch. Making the intermediate steps explicit lets us check the translation and reuse the general reasoning even when the occasion, norms and costs differ.

The design aims to capture recurring structure across cases.

- **Universal rules** express patterns that transfer across domains. Add a rule only when the existing rules cannot express an inference that recurs across domains. Keep names, case IDs and recorded answers out of the rules.
- **World and domain knowledge** supplies reusable facts and defaults. Record where each applies. A fact such as `promotes(case_x_action, case_x_goal)` that encodes a single answer defeats reuse. Keep personal assumptions with the interpretation that needs them.
- **Test reuse** by running the same rules and knowledge on new stories. Track cases per rule, uses per knowledge entry and the share of entries used in at least two cases. Check the resulting explanations for lost distinctions, such as a change of plan that disappears when only the final action is coded.

### 2.1 Source inventory and decision windows

Start with an ordered inventory of the source events. Each decision window has a unique episode ID, actor, option key and time scope. Several people can appear in one window. A further choice by the same person or a reply by someone else gets a new episode. A report that a person intended to act can remain a plan with no recorded action. A repeated habit alone supplies no initial plan.

[Input.lean](../../lib/decision-principles/DecisionPrinciples/V2/Input.lean) checks references and rejects ambiguous multiple actions, conflicting access, inconsistent revisions, duplicate premises, non-ground terms and incorrect phases. An option key cannot double as a category, occasion, actor or later feeling. The knowledge base classifies positive feelings in the later phase. Store the full event atoms in `inventory`. Their arguments distinguish different subjects and outcomes even when they share a predicate. `targets` remains available for older inputs. Omitting an observed event from that list cannot remove it from coverage. Missing occurrences appear in `missingEvents` and extra ones in `unexpectedEvents`. The independent inventory never supplies a premise or selects a candidate. A discrepancy changes the coverage audit while leaving the reconstructed graph intact.

The [account interface](../../lib/decision-principles/DecisionPrinciples/V2/NarrativeGraph.lean) compares the episode order and membership against a separate roster. It checks the first returned interpretation of each episode. Assumptions apply only to that episode. The same person may weigh a trip differently when the day and the obligations change. The current account check does not derive transitions between windows or detect every possible disagreement in prose.

### 2.2 Evidence, context and timing

| Input or result | Origin | Treatment |
|---|---|---|
| `storyFact` | A source observation with a locator | Only these nodes go in `dots`. A recorded choice belongs here. |
| `assumption` | A proposed comparison or uncertain mapping | Put in `context` and disclose its origin. Keep the whole proposed pair conditional. |
| `setting` | A task criterion such as reward maximization | Put in `context`. Test the same options under changed settings. |
| `worldKnowledge` | A [registered background premise](../../lib/decision-principles/studies/narrative-graph-v2-1/knowledge.psv) | Reuse the same declarative entries across stories. Document their scope and possible exceptions. |
| `commonSense` and `derived` | A rule application | Store the rule ID, inputs, conclusion, phase and depth. |
| `hypothesis` | A candidate priority, attention shift or paired generic conjecture | Replay in `bridges`. A source translation leaves `bridges` empty. |

The `before` phase includes circumstances, explicit goals, available evidence on each option and earlier plans. Use `detail` for circumstances that may enter a named default or remain unused. `decision` contains the action, any revision and observations first disclosed there (`at_decision`). The `after` phase preserves feelings and other results. The current rules can check compatibility with a positive feeling. They leave a later objective result open. The forward run uses the earlier facts and declared context without the answer, later outcomes or synthesized hypotheses.

### 2.3 The 18 universal rules

[Rules.lean](../../lib/decision-principles/DecisionPrinciples/V2/Rules.lean) contains the shared rule literals, forward chaining, validators and structural proofs. The fixed library size says how many rules this experiment uses. Execution cost depends on the number of facts, matching premises, iterations and candidate interpretations.

| Group | Rule ID | 1-Hop Universal Principle | Max Phase |
|---|---|---|---:|
| **Ontology & Property Inheritance (4)** | `u_category_norm` | `occasion(?x) ∧ instance_of(?x, ?cat) ∧ norm_of(?cat, ?norm) ⇒ active_norm(?x, ?norm)` | `before` |
| | `u_category_promotes` | `option(?a) ∧ instance_of(?a, ?cat) ∧ promotes(?cat, ?g) ⇒ promotes(?a, ?g)` | `before` |
| | `u_category_harms` | `option(?a) ∧ instance_of(?a, ?cat) ∧ harms(?cat, ?g) ⇒ harms(?a, ?g)` | `before` |
| | `u_property_cost` | `option(?a) ∧ has_property(?a, ?prop) ∧ imposes_cost(?prop, ?cost) ⇒ has_cost(?a, ?cost)` | `before` |
| **Motivational Reasoning (6)** | `u_norm_expects` | `actor(?p) ∧ active_norm(?x, ?norm) ∧ fulfills(?a, ?norm) ⇒ expected_behavior(?p, ?a, ?norm)` | `before` |
| | `u_expectation_motivates` | `expected_behavior(?p, ?a, ?norm) ⇒ pro_reason(?p, ?a, ?norm)` | `before` |
| | `u_goal_promotes` | `option(?a) ∧ has_goal(?p, ?g) ∧ promotes(?a, ?g) ⇒ pro_reason(?p, ?a, ?g)` | `before` |
| | `u_goal_harms` | `option(?a) ∧ has_goal(?p, ?g) ∧ harms(?a, ?g) ⇒ con_reason(?p, ?a, ?g)` | `before` |
| | `u_cost_deters` | `actor(?p) ∧ has_cost(?a, ?cost) ∧ avoids(?b, ?a) ⇒ con_reason(?p, ?a, ?cost) ∧ pro_reason(?p, ?b, ?cost)` | `before` |
| | `u_unmet_prereq` | `requires_before(?p, ?a, ?cond) ∧ unmet(?p, ?cond) ∧ avoids(?b, ?a) ⇒ con_reason(?p, ?a, ?cond) ∧ pro_reason(?p, ?b, ?cond)` | `before` |
| **Structural Combination (2)** | `u_competing_forces` | `pro_reason(?p, ?a, ?r_pro) ∧ con_reason(?p, ?a, ?r_con) ⇒ tension(?p, ?a, ?r_pro, ?r_con)` | `before` |
| | `u_blocked_substitute` | `has_goal(?p, ?g) ∧ option(?orig) ∧ promotes(?orig, ?g) ∧ blocked(?p, ?orig) ∧ option(?sub) ∧ promotes(?sub, ?g) ∧ feasible(?p, ?sub) ⇒ forced_substitute(...)` | `before` |
| **Story Connection (6)** | `u_connect_initial_plan` | `initial_plan(?p, ?b) ∧ pro_reason(?p, ?b, ?r) ⇒ explains(initial_plan, ?b, ?r)` | `before` |
| | `u_connect_substitute` | `forced_substitute(?p, ?sub, ?orig, ?g) ∧ actual_action(?p, ?sub) ⇒ explains(actual_action, ?sub, ?g)` | `decision` |
| | `u_connect_action_precedence` | `tension(?p, ?a, ?r_pro, ?r_con) ∧ actual_action(?p, ?a) ∧ outweighs(?p, ?r_pro, ?r_con) ⇒ explains(actual_action, ?a, ?r_pro)` | `decision` |
| | `u_connect_avoid_precedence` | `tension(?p, ?a, ?r_pro, ?r_con) ∧ avoids(?b, ?a) ∧ actual_action(?p, ?b) ∧ outweighs(?p, ?r_con, ?r_pro) ⇒ explains(actual_action, ?b, ?r_con)` | `decision` |
| | `u_connect_reversal` | `initial_plan(?p, ?b) ∧ changed_mind(?p, ?b, ?a) ∧ pro_reason(?p, ?a, ?r) ∧ salience_shift(?p, ?r) ⇒ explains(changed_mind, ?a, ?r)` | `decision` |
| | `u_connect_outcome` | `actual_action(?p, ?a) ∧ pro_reason(?p, ?a, ?r) ∧ later_feeling(?p, ?feel) ∧ instance_of(?feel, positive_feeling) ⇒ coherent(later_feeling, ?feel, ?r)` | `after` |

### 2.4 Search and evidence credit

[The interpreter](../../lib/decision-principles/DecisionPrinciples/V2/NarrativeGraph.lean) first closes the graph without new hypotheses. It checks for an explicit block and for opposing effects on the same goal. Then it tries existing positive reasons for the recorded actor and option. It tests priorities against outstanding opposing reasons and a shift in attention where a reversal needs one. It can use a shift alone. It never ranks a reason above itself or combines different candidate accounts into a single ordering.

A generic conjecture can propose that an action is valued and serves personal fulfillment. It is available only as a pair for that actor and action. It is a possible reading of sparse evidence. Its ability to fit almost any choice gives it no evidential weight. This bounded search makes no claim of finding all possible explanations or the globally smallest set of assumptions.

[Coverage.lean](../../lib/decision-principles/DecisionPrinciples/V2/Coverage.lean) reports the event, link, supporting roots, rules, exact input leaves, opposing reasons and unanswered opposition. A `rule` link has an explicit `explains` or `coherent` step with the event as a premise. An `unopposed` link uses a positive reason for the same person and option with no unresolved objection. Multiple options may qualify. `noLink` identifies a gap.

| Event status | Meaning | Counts toward coverage |
|---|---|---|
| `supported` | A trace uses a substantive earlier source premise and the declared knowledge. | Yes |
| `conditional` | Such a trace also relies on an assumption, setting or hypothesis. | Yes, reported separately |
| `generic` | The trace uses the generic fulfillment conjecture. | No |
| `unsupported` | A trace exists but has no substantive earlier source premise. | No |
| `unresolved` | A link is absent or an objection remains unanswered. | No |
| `blocked` or `conflict` | The record collides with a hard block or an unresolved effect on the same goal. | No |

The case-level `tier` describes the search. A deduction can still use declared context. Use event status for evidence counts. Keep three questions separate. Does the action have a reason? Are all inventoried events connected in every episode? Which source facts remain outside the credited paths? `complete` answers the event question. Check `unusedFacts` as well when asking whether every fact contributes. `unusedAssumptions` lists contextual or inferred premises that no event trace used.

## 3. What Lean verifies

The [original checks](../../lib/decision-principles/studies/narrative-graph-v2/Verify.lean) and [additional checks](../../lib/decision-principles/studies/narrative-graph-v2-1/Check.lean) exercise the public interface. The guarantees are conditional on the coded inputs and the stated rules.

- Rule validation checks the conclusion vocabulary, arity, bound variables, phase limits and domain-independent literals. Ordinary rules cannot create source facts, task settings, personal priorities or hypotheses. The knowledge checker rejects duplicates, cycles in the taxonomy, and directly opposed effects of one category on one goal.
- The closure preserves input nodes, arity and groundness under the documented preconditions. Decision and later nodes cannot enter earlier rules. The interpreter labels hypotheses. For any validated request, `interpretation_replays_exactly` proves that submitting a returned candidate’s assumptions to the public evaluator reproduces its derived nodes, ordered steps, rule IDs and coverage report.
- `interpretation_no_priority_cycles` excludes a directed priority loop of any length for one actor and episode. `unopposed_root_is_scoped` ties an unopposed reason to its actor and option. `credited_requires_evidence` requires a nonempty path, source evidence, no generic premise, no hard conflict and no unanswered opposition.
- `complete_account_credits_every_event` proves that every event in a complete account is credited. The regression proofs also exercise mixed effects, actor confusion, both input orders for multiple actions and an existing-goal reversal.

The proofs do not determine whether a translator coded a sentence correctly or a cultural default applies to a given household. They establish neither actual motives nor causal truth. Exact graph replay and source-removal checks supply additional experimental evidence.

## 4. Evidence for scaling

The [v2.1 study](../../lib/decision-principles/studies/narrative-graph-v2-1/README.md) froze the 18 rule literals and 22 knowledge entries. It kept the earlier [20 curated inputs](../../lib/decision-principles/studies/narrative-graph-v2/README.md) and [2,000-row report](../../lib/decision-principles/studies/narrative-graph-v2/SCALE_2000.md) unchanged. The old action-only measure credited all 1,954 scored rows even after removing their situations. The revised measure credits **zero** in both erased versions, including the rival-answer control.

| Evidence | Result | Interpretation |
|---|---|---|
| Original 2,000 inputs under the new checks | 265 supported, 1,429 conditional, 259 generic, one conflict and 46 unscored | Isolates the effect of the evaluator while preserving earlier coding errors. |
| Same roster after source corrections | 23 of 480 narrative actions have support. 1,424 of 1,474 trial actions have conditional support. | Structured tasks account for most connections. Keep projections distinct from whole stories. |
| Primary fresh pilot | 9 of 96 actions and 5 of 61 accounts with decisions have coverage. | All nine links depend on explicit context. |
| Additional stress sample | 7 of 41 actions and 0 of 20 accounts have coverage. | The same rules handled several opposing reasons and left many follow-up events open. |

Across the two fresh samples, 18 of 238 inventoried events were connected. The five complete accounts all retained unused source details. Seven knowledge entries contributed to a credited event and three did so in multiple accounts. The [case sheets](../../lib/decision-principles/studies/narrative-graph-v2-1/CASES.md) show where the rules stop.

The two local frozen translators shared a menu and segmentation. The initial format yielded one exact agreement on comparable facts among 31 jointly valid episodes. With a boolean checklist there were 56 jointly valid episodes and zero exact agreements. When checked against the [independent event list](../../lib/decision-principles/studies/narrative-graph-v2-1/reading_checks.json), the checklist translations with all events linked fell from 21 to eight for Phi-4 and from five to two for Llama 3. None matched all comparable source facts. The [earlier premise audit](../../lib/decision-principles/studies/narrative-graph-v2-1/support.psv) documents the source ranges and coding judgments behind the credited pilot paths.

## 5. Executable decision programs

**Separate the tests.** Can the language express the intended process with all premises supplied? Does the interpreter execute that process correctly? Can a reader extract those premises from a source? How often does the knowledge library supply a missing premise on new cases? Each question needs a different experiment.

| Question | Hold fixed | Change | What would reveal a problem |
|---|---|---|---|
| Representation | Explicit situations, option meanings and intended distinctions | Remove a necessary premise or replace certainty with a chance | The intended distinction cannot be expressed or has no effect on the trace. |
| Execution | Earlier data, settings, knowledge and a saved policy | Reverse the recorded action, change later events, swap option names or replay the policy | An answer changes the earlier result, a renamed option receives different treatment or a reported program fails to run. |
| Translation | Source, event inventory, menu and rules | Reader or deterministic adapter | A claim lacks textual support, has the wrong speaker or time, or an event disappears. |
| Knowledge | Coded inputs and program | One scoped default | It fails its activation or exception tests, changes unrelated cases or works only for a particular answer. |

### 5.1 What runs

The [v2.2 study](../../lib/decision-principles/studies/narrative-graph-v2-2/README.md) adds a separate [Lean interface](../../lib/decision-principles/studies/narrative-graph-v2-2/Run.lean). Sections 2–4 describe the v2.1 event engine, which remains available for replay. The program interface accepts one decision maker and two options per window. It shares the 18 rules, the property evaluator and the priority resolver. The additional comparisons run in Lean before the event audit. They have their own proofs and regression tests.

1. **Bind facts.** A [window](../../lib/decision-principles/DecisionPrinciples/V2/ProgramInput.lean) names a scope and an access setting. Its story retains the decision and later events. Its earlier projection removes them, the target list and the inventory. A proposed alternative or uncertain effect is an explicit assumption. A supplied inventory must match the events exactly. A program cannot take a supplied explanation in `bridges`.
2. **Derive reasons.** [Compile the graph](../../lib/decision-principles/DecisionPrinciples/V2/ProgramGraph.lean) from earlier observations, context and the fixed library. Trace direct effects, pending requirements, conditional costs and reasons for each option. Keep the rule, premises, missing tests, defaults and unused observations visible. Multiple paths to the same reason give it one vote.
3. **Run without the decision.** [Compare the options](../../lib/decision-principles/DecisionPrinciples/V1/Process.lean) under the declared access policy. Exclude hard blocks. A sole available option can be required without any inferred motive. Under `requireKnown`, an access gap prevents selection. Under `assumeOffered`, record which options require that assumption. Shared effects, competing reasons, mixed effects, unanswered objections and absence of reasons have separate results.
4. **Reconstruct.** [Fit](../../lib/decision-principles/DecisionPrinciples/V2/Program.lean) uses recorded actions to constrain the order of existing reasons. One reason for the chosen option can outrank all competing reasons. Try each sufficient local order, combine across the explicitly shared actor and scope, reject cycles and run surviving policies on all windows. Keep distinct witnesses. The search fails explicitly above 4,096 combinations at a step. No score or example-specific rule breaks a tie.
5. **Return to the story.** [Audit the events](../../lib/decision-principles/DecisionPrinciples/V2/ProgramAudit.lean) first without priorities, then with the active ones, then with each useful additional attention shift for a recorded reversal. An action explanation requires both selection and a credited event path. A stated later result can agree or disagree with an explicit direct effect or remain merely possible or unmodeled. Agreement alone supplies no causal link.

### 5.2 Does a premise do any work?

In H100696.1, the writer wanted to move and had to sell the house first. With a generic `task_execution` label Lean could select selling after the sale requirement was deleted. The label already contained the useful inference. The revised program states `goal_requires(writer, relocate, house_sold)`. Under the assumptions that a sale is pending, selling completes it and keeping the house leaves it unsold, `u_clear_prerequisite` favors selling. Remove the requirement, the pending state or either effect and the direction disappears. Whether the writer moved stays unknown.

In H32231.1, the writer looked for a ride. Searching offers no guaranteed ride. A possible interpretation needs two extra inputs, a chance of finding one by searching and a willingness to try when the alternative offers no chance. With those inputs `u_only_prospect` favors trying. Remove either and both actions remain. The program never predicts that a ride was obtained.

In Sai8xi5, the writer and mother accepted a weekend trip and declined Wednesday. Returning a favor can outweigh the drive on the weekend. The opposite order would explain Wednesday alone but contradicts the weekend order under the stability assumption. A late finish, long return trip and early work start can jointly impose a separate time cost. One surviving policy ranks that cost above returning the favor, and returning the favor above avoiding the drive. Remove the early start and the same policy favors attending on Wednesday. The ticket shortage and the friend's proposal still need their own accounts.

### 5.3 What the checks establish

`fit_replays` proves that each policy returned by a successful fit is a valid order and selects each recorded action when rerun on that window's earlier projection. `fixed_policy_ignores_record` proves the forecasts agree for valid assessments sharing that projection, library and policy. Refitting after changing a record may yield a different program. Other theorems require a contrast for progress, explicit permission for a chance, all premises for a default and exclusion of blocked options. The [finite comparison](../../lib/decision-principles/studies/narrative-graph-v2-2/Check.lean) checks 2,916 pairs of small decisions against six independently enumerated total orders. This check concerns existence in that finite family.

On the [unchanged development inputs](../../lib/decision-principles/studies/narrative-graph-v2-2/summary.json), 35 of 160 recorded actions admitted a selecting program under assumed access. Of those, 24 also had an earlier evidential link under the event audit. All 320 runs retaining only actor, menu, contrasts and either recorded choice produced no program. These are tests of the given inputs and procedure. They cannot establish the truth of an assumed effect, the source reader's accuracy or an actor's actual priority.

### 5.4 Boundary of the model

**Ready for controlled use** with grounded binary comparisons, explicit assumptions and a fixed order within a declared scope. The test can distinguish a missing local reason from an inconsistent shared order. The same final choice can conceal different processes, so a successful replay alone is insufficient. Require a change that should matter and a change that should leave the decision alone.

**Open representation work** includes policies that revise a goal, learn from an earlier outcome or switch priorities for a stated reason. The caller still supplies the sequence, actor identity, persistence of earlier facts and which decisions may share a policy. A new fact in a later window has to be supplied independently. A priority search cannot discover an unrepresented action effect. A chance is qualitative. Negotiation between actors, planning over branches and programs for larger menus require their own tests. The next language test should hold the story coding and knowledge fixed and compare an explicit state update against independently coded snapshots.

## 6. Coding agents and evidence

Use [the maintenance workflow](CODING-AGENTS.md) to assign Codex, Claude Code and agy small, reviewable changes to a reader, its tests or a proposed knowledge entry. Run source repairs with fixed knowledge and knowledge repairs with fixed facts. A coding agent may propose a change between runs. Only source review can accept a corrected extraction. Lean alone derives and tests the explanations during a run. Keep a new group of stories separate for evaluating each approved change.
