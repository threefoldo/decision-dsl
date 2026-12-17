# One context, many ways to reason

**Design proposal · 15 December 2026**

[Interactive example](rooms.html) · [Decision Quality review](decision-quality.md) · [Library review](review.md) · [Execution contract](contract.md) · [Research comparison](../../literature/context-and-process/README.md)

**Lean walkthrough · 16 December 2026.** [Open the notebook in Ratchet](https://ratchet.reasonrig.com/notebooks/project/decision-dsl?file=1215-decision-dsl-design.rnb.json) or [read the saved results](notebook.html). Follow one family visit through the layers and [change the activity](notebook.html#compare) to separate two explanations. Then test whether a habit can justify a requirement in a donation decision. Two short exercises reuse the library for meeting rooms and a risky choice.

A recipient has donated to charities they trust. They like what they hear about a new charity and want to learn more. Does that mean they will wait before giving? In [conversation 15830](https://ratchet.reasonrig.com/projects/decision-dsl/p/case-pfg-15830.html), the same information supports several readings. A wish to learn more might decide the choice, compete with a desire to help, or have no bearing on giving today.

**Represent every decision with two parts.** The **context** says what was known, by whom and when. The **process** says how to use that information. Each task names a reusable process whose steps come from the library. Changing a belief, a menu or a past experience changes the context. Changing how much a past experience matters changes the process.

~~~text
                      DECISION
         context at t          process
               └───────┬─────────┘
                  run in Lean
                       ↓
         options, reasons, gaps, assumptions
                       ↓
               freeze the result
                       ↓
  recorded choice ──→ compare ──→ fit and evidence credit
~~~

The record lives outside the decision. A trace is what a process produced. Several processes can explain the same choice, and the person's actual motive can remain unknown.

The [Lean representation notebook](../../nbs/1215-lean-representation.rnb.json) asks how to keep a growing library reliable. **Prove what a routine guarantees. Check whether the evidence justifies using it here.** For example, Lean can prove that two routines always agree when participation requires being present. Only evidence about this gathering can tell us whether that condition holds. [See the Easter visit](decision-quality.md) and the [checked composition](Composition.lean).

## Use Decision Quality to decide what to examine

The [six requirements of Decision Quality](https://onlinelibrary.wiley.com/doi/10.1002/9781119176657.ch02) apply across both parts. They give the reviewer questions to ask in any domain. Each question can lead to new evidence, an alternative interpretation or a test of the process.

| Requirement | What belongs in context | What a reusable process can do |
|---|---|---|
| Frame | Who decides, for what purpose, within which boundaries and by when? | Check that the actions answer that question. Preserve the old frame if the question changes. |
| Creative alternatives | Which actions did the actor consider, control or believe available? Which did we add? | Generate a meaningful rival and test feasibility. Keep a proposed alternative in its own comparison. |
| Relevant and reliable information | What did the actor know or expect about each consequence? From which source and when? | Trace claims to consequences. Vary an uncertain premise to find out whether better information could matter. |
| Values and tradeoffs | Which consequences mattered to whom? What sacrifice would they accept? | Apply a stated priority or compare named hypotheses. Keep each preference separate from the property it evaluates. |
| Sound reasoning | What evidence supports the beliefs, judgments and assumptions used? | Compare every option on the same terms. Show dependencies, disagreements and conditions that reverse the result. |
| Commitment to action | Who can authorize, resource and carry out the action? What support exists? | Check readiness. Track the choice, execution and later effects separately. |

**Review the dependencies.** A price matters through its effect on a budget or another valued consequence. A comparison needs a reason to prefer one consequence. A recommendation alone gives nobody authority to act. Six populated fields can still leave these connections missing.

Use the [project's D01–D06 operations](../../learning/reference/FRAMEWORK-OPERATIONS.md#L23-L30) for these questions. **D07** revisits the weakest part we can assess and asks whether improvement is worth the time and cost. Leave unassessable parts visible. **D08** learns from execution and outcomes for a future decision. Preserve the earlier context. The [improvement process](https://www.decisioneducation.org/principles-of-decision-quality/process-for-making-quality-decisions) starts with the frame and revisits alternatives, information and values as needed.

For reconstruction, the review limits what we can claim about a decision. For advice, it can guide the next inquiry before acting. A [good outcome](https://www.decisioneducation.org/principles-of-decision-quality/defining-decision-quality), a match to the recorded answer and a valid Lean proof each answer a different question.

## Build both libraries in layers

| Layer | Context supplies | Process supplies |
|---|---|---|
| **Core** | Actors, time, alternatives, typed values, source references and unknowns | Operations to select evidence, compare values, combine results and carry the evidence through each step |
| **Shared patterns** | Reusable descriptions of a goal, resource limit, prior experience, belief, outcome distribution or condition | Routines for checking a prerequisite, comparing means to a goal, computing expected utility, satisficing or resolving competing priorities |
| **Domain** | Local concepts and their roles. A gift has an amount, a recipient and a funding source. A purchase has a price, an item and a seller. | A giving routine might check a reserve and compare expected benefit. A purchase routine might check the same reserve and compare product suitability. |
| **Episode** | This actor, this offer, these earlier statements and these possible actions | A reference to a versioned task routine with its inputs bound. The case adds no new rules. |

A domain **imports** only the descriptions and operations it needs. A donation can involve money, social influence and trust at once. A dataset adapter translates its fields into that vocabulary. A new dataset about giving can use the same routines.

Keep the connection explicit. For example, a gift amount and a purchase price can supply the cost for a shared reserve check. The check still needs available funds and a reserve. This follows [PROTÉGÉ-II's separation of domain terms and method inputs](https://cdn.aaai.org/Symposia/Fall/1995/FS-95-04/FS95-04-006.pdf#page=5) and [DMN's use of callable decision functions](https://www.omg.org/spec/DMN/1.5/PDF#page=23).

Before reading answers, register a task's permitted routines, their input requirements and any primary comparison. Lean binds the available facts to these routines, shows which ones lack premises and runs the eligible alternatives. A missing input may block one routine while another still applies. The author of a case cannot insert a custom reasoning chain or pick the winner.

The core should change rarely. [Expected utility](https://plato.stanford.edu/entries/decision-theory-descriptive/) is a shared routine. It combines beliefs, a utility function and a weighted sum. Choosing the highest score is another step. The same machinery can compare money, time or other consequences once a model supplies compatible utilities. [An ordered search](https://doi.org/10.2307/1884852) can stop at the first satisfactory offer. The library should support both.

### Trace one option through the layers

The four layers describe **where a definition belongs**. The trace describes **what happened in one run**. [Open the family visit in Ratchet](https://ratchet.reasonrig.com/notebooks/project/decision-dsl?file=1216-family-visit.rnb.json) to read the code one block at a time. See also the [shorter walkthrough](notebook.html#layers) and [replay commands](#replay-the-family-visit).

| Layer | Context for the video option | Process that uses it |
|---|---|---|
| Core | A feature can be true or false. Availability can be unknown. | [`eliminateByAspect`](../../lib/decision-principles/DecisionPrinciples/Foundations/Choice.lean) keeps options with a feature if any have it. |
| Shared pattern | Each eligible option has features that can be tested in order. | [`prioritizeAspects`](../../lib/decision-principles/DecisionPrinciples/ChoiceRules.lean) passes the survivors of each preference to the next. |
| Interaction domain | A live video call gives contact. Participation depends on the task. | [`offers` and `choose`](../../lib/decision-principles/DecisionPrinciples/Interaction.lean) derive the features and supply the ordered tests for each priority. |
| Episode | A is a 720-minute trip, B is staying away, C is a hypothetical call. | [`compareOptions visit`](DesignLesson.lean) runs every registered priority across the possibilities. |

When C is available, contact keeps A and C. A preference for sharing a place leaves A. A preference for joining an on-site activity also leaves A. Change only the task to a live conversation and the latter keeps A and C. The proof of agreement for an on-site task is conditional. The source never establishes that there was one.

The [giving pilot](layered-context.md) illustrates the order of execution. Keep earlier claims and proposed defaults separate, resolve each needed premise with its source, then screen options, evaluate reasons and apply priorities. A screen may end the run early. In either domain, record the forecast before comparing it with a choice.

## Change one part at a time

[Try six saved Lean runs](rooms.html) for a synthetic meeting. All three rooms have enough seats. Remote guests need video. East and the Annex are quiet. The Annex is closest, followed by West. The organizer puts quiet first. A hypothetical routine puts walking distance first.

| Context change | Quiet first | Shortest walk first |
|---|---|---|
| The Annex lacks video | East | West |
| The Annex has video | East and Annex tie | Annex |
| Video in the Annex is unknown | Incomplete | Incomplete |

Read across to change the process. Read down to change the facts. A leading reason can keep two rooms. Breaking that tie with distance would require a different stopping rule. The [replay](rooms.py) uses the existing [room model](../../lib/decision-principles/studies/properties-v1/examples/rooms.json) without a recorded answer.

## Give context as much structure as reasoning

Store each observation once. Let different routines ask different questions of it. Start with the actor, target, cutoff and menu. Following [influence diagrams](https://doi.org/10.1287/opre.34.6.871), distinguish what affects the outcome from what the actor could know at the time.

| Question | Context | Process |
|---|---|---|
| Can I act? | Offer, access, cost, available funds, who imposed a condition | Check feasibility. Test personal commitments and external norms separately. |
| What might happen? | Described odds, the actor’s own expectations, other people's claims | Compare consequences under a named belief model. |
| What matters to me? | Stated goals, preferences, reference points, separately measured tendencies | Apply a priority, value a change from a reference point or test an alternative tradeoff. |
| What happened before? | Earlier actions, feedback the actor actually saw, their order and scope | Retrieve comparable experiences, update a belief or test whether recent events matter more. |

### Where does bias belong?

**A prior loss is an event, a reference point is a value, and loss aversion is a hypothesis about valuation.** Put an independently measured tendency in context with its source and scope. Put the operation that gives losses extra weight in the process. Treat a guessed weight as a named assumption. Inferring it from the choice being explained would make the replay circular. [Reference-dependent valuation](https://doi.org/10.1007/BF00122574) illustrates why all three pieces matter.

The same distinction applies to recency bias. Save the sequence of experiences and whether the person could stop sampling. Compare a routine using the whole history with one emphasizing recent events. In [a review of 80 data sets](https://pubmed.ncbi.nlm.nih.gov/29239630/), the role of recency varied with control over stopping. A universal recency setting would hide that difference.

## Follow one decision

The comparison below uses the `properties-v1` study. The [notebook's giving example](notebook.html#giving) uses the hand-built [`layered-context-v1` case](../../lib/decision-principles/studies/layered-context-v1/Check.lean). That case tests whether to allow a personal-history default while keeping the policy's checks fixed. The two studies ask different questions of the same conversation.

**1. Read the source.** In [15830, turns 15837–15850](../../pages/pfg_turns.psv#L9-L22), the recipient recognizes a need, reports prior gifts elsewhere, hears the current offer and wants to investigate. The fundraiser describes the impact. The recipient's expectation about impact is unknown. The next reply contains both a decision and a stronger condition. Neither enters this run.

**2. Bind the context.** This is proposed notation. The [exact program used today](../../lib/decision-principles/studies/properties-v1/README.md#follow-one-decision) is already replayable.

~~~text
context
  actor       recipient                     cutoff   after turn 15850
  target      positive donation from this payment
  options     G give any positive amount [offered]   K keep all [assumed available]
  concern     children lacking food and clean water             @15837
  history     small gifts to trusted organizations elsewhere    @15845
  offer       some or all of this payment                       @15846
  current     unfamiliar charity @15847     wants to learn more  @15849
  appraisal   charity sounds well intentioned                   @15849
  impact      fundraiser's claim @15850     actor's belief unknown

process       giving.respondToOffer(version, reviewPolicy)
~~~

**3. Apply shared comparisons.** The existing Lean run can treat investigation as a reason to avoid committing now. It compares the same property on both options. G commits now and K does not. A separate route from recognized need to possible help favors G. The policy determines what happens when the two reasons compete.

| Policy on these same facts | Leading reasons in the saved run | Survivors |
|---|---|---|
| Give the plan priority | Check first | K |
| Consider the plan alongside other reasons | Care favors G. Reliability, research and the current check favor K. | G and K |
| Require a stronger statement before using the plan | Care | G |

**4. Compare.** Both the first chat position and the recorded donation were K. Only the first row was the study default. The other two are unscored sensitivity checks. The match depends on how a plan is treated. It does not establish a personal veto or a plan to donate later. [Trace and limits](review.md#what-the-trace-actually-says)

## Why start with context?

Across 247 donation cases, 15 groups of identical programs after masking source references contain **both** recorded choices. Those groups cover 90 cases. A deterministic rule using only these inputs must leave at least **33** cases wrong or unresolved. Preserving whether keeping the payment was explicitly offered or assumed changes that lower bound to 30. Whether that distinction improves predictions still needs testing. [Reproduce the audit](review.md#how-much-can-a-new-rule-recover)

When a case fails, first check the target and source, then the domain mapping, then the routine, then the shared operation. If rival explanations still fit, look for a subsequent decision on which they disagree. Preserve the uncertainty if there is no such evidence.

## What to test next

The [layered context pilot](layered-context.md) already runs five policies on 406 development cases. It separates defaults from direct claims and shows which priorities came from policy. A [check of the alternatives](review.md#does-the-pilot-preserve-the-origin-of-an-option) found that 70 donation menus needed a different label for how the option to keep the money entered the comparison. Correcting those labels left every forecast intact. Source fidelity needs its own test.

Start with **“Must something happen before I can act?”** across donations, personal commitments and purchases. Record the condition, its owner, the affected action, its current status and whether a genuine alternative exists. Run the same check on all options. Compare a binding requirement with a soft reason and with no recorded requirement. [Four cases that separate these readings](contract.md#one-check-across-domains)

1. **Preserve the baseline.** Project the richer context back into the current format and reproduce all 32,886 existing case-policy comparisons. Keep old inputs and releases intact.
2. **Change one thing at a time.** First change only how facts are preserved. Then hold those facts fixed and change the routine. Track lost matches, false exclusions, unresolved cases and assumptions as well as new matches.
3. **Test transfer.** Freeze the mappings and routines before reading fresh answers. Require an independently supported distinction on fresh groups in at least two datasets before promoting a shared rule. Report failures and results by domain, menu origin and target. The existing donation reserve has already been used.

The library grows first by adding a missing fact type or a new binding, next by composing a domain routine, and only occasionally by defining a new shared operation. The [implementation sequence](contract.md#implementation-sequence) keeps this work separate from the frozen studies.

## Replay the family visit

The [family visit notebook](../../nbs/1216-family-visit.rnb.json) follows the interaction comparison for HappyDB 78836. Its [Lean export](FamilyVisit.lean) has the same cell numbers as the saved notebook.

| Part | Where it comes from |
|---|---|
| `def visit` | The [plan codes](../../lib/decision-principles/studies/interaction/plans.psv#L3) and option keys in the study. The [formatter](check_family_visit.py) writes the `interaction` part of the existing `--factors` export as a Lean value. |
| `compareOptions`, `choose` and `offers` | The [interaction library](../../lib/decision-principles/DecisionPrinciples/Interaction.lean), using [ordered preferences](../../lib/decision-principles/DecisionPrinciples/ChoiceRules.lean) and [one soft preference](../../lib/decision-principles/DecisionPrinciples/Foundations/Choice.lean). |
| `recorded` and `grade` | The writer's action and a local call to [`assess`](../../lib/decision-principles/DecisionPrinciples/Reconstruction.lean) after the forecast. B is a control. |
| Trace helpers, exercises and proof examples | The lesson. The forecast has no dependency on these blocks. |

Run from the repository root. The first command prints only the generated case input. The second prints exactly what Lean needs to define the forecast. The third replays every cell, checks the quoted library definitions and compares with [CaseTrace](../../pages/CaseTrace.lean).

~~~sh
python3 design/context-and-process/check_family_visit.py --input
design/context-and-process/lean --book 1216-family-visit --source FORECAST </dev/null
python3 design/context-and-process/check_family_visit.py
~~~

To run the whole export with Lean alone, use the pinned toolchain and Lake.

~~~sh
(
  cd lib/decision-principles &&
  lake build DecisionPrinciples.V1 &&
  lake env lean ../../design/context-and-process/FamilyVisit.lean
)
~~~

To refresh the export after saving notebook edits, run `design/context-and-process/lean --book 1216-family-visit --export > design/context-and-process/FamilyVisit.lean`.

## Replay the design lesson

The [notebook](../../nbs/1215-decision-dsl-design.rnb.json) contains the inputs, Lean commands and saved outputs. Ratchet uses its Shell runner. The [launcher](lean) assembles the named blocks and calls Lake. It uses saved declarations from earlier blocks and the shared definitions above the first case in the giving study. It never uses saved results as evidence. Save edited definitions before running dependent cells.

Run the [exported program](DesignLesson.lean) from the repository root with the pinned Lean toolchain and Lake. This path needs neither Python nor Ratchet.

~~~sh
(
  cd lib/decision-principles &&
  lake build DecisionPrinciples.V1.LayeredContext &&
  lake env lean ../../design/context-and-process/DesignLesson.lean
)
~~~

Use Python 3.10 or later for the cell checks. The first command prints the exact source loaded for the visit forecast. The second checks the saved outputs, the standalone program, the inputs and the effect of changing a premise or the record. The final command checks the [reading copy](notebook.html) against nine answer-free forecasts and two scoring keys each. Only regenerating or checking the reading copy needs Mistune 3 and Pygments with a Lean 4 lexer.

~~~sh
design/context-and-process/lean --source FORECAST </dev/null
python3 design/context-and-process/check_lesson.py
python3 design/context-and-process/render_lesson.py
~~~

After a deliberate notebook edit, rerun and save its cells. Regenerate the program with `design/context-and-process/lean --export > design/context-and-process/DesignLesson.lean` and update the reading copy with `python3 design/context-and-process/render_lesson.py --write`. The [original Python-based notebook](archive/1215-decision-dsl-design-v1.rnb.json) remains available for comparison.
