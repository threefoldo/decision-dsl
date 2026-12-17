# What a domain must supply

[Proposal](README.md) · [Current code and evidence](review.md) · [Research notes](../../literature/context-and-process/README.md)

This is a proposed contract, illustrated in pseudocode. The [existing JSON interface](../../lib/decision-principles/studies/properties-v1/README.md#input-contract) remains executable.

## Two inputs and a separate check

~~~text
Decision  = (Context, ProcessRef)
run       (context, resolve(processRef)) → trace
check     (frozen trace, target record)  → fit, evidence credit
~~~

A target specifies **whose response, to which opportunity, at what point, in what form**. A process declares its input types and result type. Most current results are sets of action keys. An allocation routine can return feasible allocations, and a belief update can return a distribution for a later step. Each target needs its own comparison, fixed before the record is opened. A chat position and an actual transfer stay separate even when they share a menu.

### A decision and the work of studying it

The [1215 notebook](../../nbs/1215-lean-representation.rnb.json) describes how to organize the work around the two inputs. The **artifact graph** records each result and what it depends on. The **skill library** describes the operations that can produce or check it. The **task process** chooses which skills to run. This last process belongs to the researcher. A candidate reasoning process belongs to a hypothesis about the actor.

~~~text
source passages → attributed claims → context at the cutoff ─┐
routine version → bindings, parameters and dependencies ─────┴→ Lean trace
                                                                ↓
source + context + trace → Decision Quality review         frozen prediction
                                                                ↓
record of the decision ──────────────────────────────────→ fit and evidence credit
execution + outcomes → later review → evidence for a new episode
~~~

Use the [current registry](../../library/index.v1.yaml#L41-L53) and [workflow](../../library/catalog.v1.md) as the starting point. A frozen translator can supply claims when codes are absent. Python validates the data and displays results. Lean runs the comparisons. For every artifact, retain its version or digest, parents, generating operation and check. A changed scoring key invalidates the score. A changed source binding requires a new context, review and replay, even if all predictions coincide.

### What a composition inherits

An operation declares what it **requires** and what it **guarantees**. For `A` followed by `B`, show that A's guarantee meets B's requirements. Prove separately that any property needed after B survives B. Record the missing premise if that implication fails. For example, having at least one action after a screen is sufficient for a nonempty soft comparison. Inferring a preference contrast also requires a real rival.

| Question from the notebook | Check against the current library |
|---|---|
| Can a long composition inherit a guarantee? | [`softChoices` and `append_narrows`](Composition.lean) prove that any finite sequence of soft preferences preserves a nonempty starting menu and appending more can only narrow it. A hard screen can empty it. Changing the menu or reordering the preferences needs a new comparison. |
| When can two calculations share work? | [`onSite_same_choices`](Composition.lean) permits reuse of the selected keys under the on-site condition. Keep both reason names and their premises. A live task is a checked counterexample to unconditional reuse. |
| Can a shortcut preserve all the information a caller sees? | [`directFirst_eq`](Composition.lean) proves equality to the pilot's property resolver for every input. When a matching direct claim exists, it can skip the defaults and still preserve conflicts and provenance. This checks a property lookup. It gives no timing estimate for the full evaluator. |
| What remains outside the proof? | The [synthetic premise test](Composition.lean) shows that strict mode can admit an assumed claim supplied as an earlier actor claim. Strict mode disables hierarchy defaults. The adapter must still justify the speaker, time and basis. |

Keep the small general definition as the reference. Register a faster composition with its domain of validity, proof or replay evidence and measured cost. Compare every promised output, including unknowns, ties, provenance and errors. A new claim about human behavior requires independent evidence even if the code uses only existing operations.

### Context is a view of sourced claims

Use one evidence store per episode. The context for a run exposes only the claims within its cutoff and scope. Each typed value travels with the following information.

| Field | Purpose |
|---|---|
| Subject, property, value, unit | Specify exactly what the claim describes. A price has a currency. A probability has an event and a conditioning action. |
| Speaker, observer, affected actor | Keep a seller's claim distinct from a buyer's belief. Hearing a claim establishes exposure. Acceptance needs its own evidence. |
| Event time, time learned, source location | A fact about yesterday first reported tomorrow stays out of today's blind run. Retrospective testimony has a separate evidence window. |
| Basis and scope | Distinguish an observation, a report, a stated requirement, an elicited estimate or an analyst's assumption. Record the action, relationship and interval to which it applies. |
| Parents | Link derived values back to the cited premises and versioned operation. Keep duplicate uses of one passage visible. |

Use the same fields for options and their properties. Preserve three different questions. Was the option mentioned or supplied by an analyst? Could the actor actually take it? Did the actor regard it as available? A factual obstacle can coexist with a mistaken belief. A routine predicting intention must say which perspective it uses. An execution check uses actual access.

A missing claim stays unknown. A negative claim needs evidence. Retain competing accounts with their sources. An unresolved conflict can block an inference or produce named alternative readings. A single run cannot assume both readings. A hypothetical value never replaces its source value.

For histories, keep ordered events and the feedback available to this actor. Recompute state with a declared update rule over the prefix. A previous choice may constrain the next prediction once it has become history. Keep the analyst's surviving candidate explanations separate from what the actor knows. Freeze each step before revealing the corresponding record.

### Bind the vocabulary without deciding the case

The [PROTÉGÉ-II paper, figure 6](https://cdn.aaai.org/Symposia/Fall/1995/FS-95-04/FS95-04-006.pdf#page=5) shows how to map a domain vocabulary to the inputs of a reusable method. Keep these mappings in the versioned domain library. For DecisionDSL, a mapping can rename a field, convert units exactly or connect a role to a cited value. Any disputable interpretation must appear as a reasoning step.

~~~text
shared context     Commitment(action, cost, funds, protectedBalance)
giving             bind(action = gift,     cost = amount, funds = wallet, protectedBalance = reserve)
purchase           bind(action = purchase, cost = price,  funds = wallet, protectedBalance = reserve)
shared process     preservesReserve(x) = x.funds − x.cost ≥ x.protectedBalance
~~~

All amounts must refer to the same resource, account and time, with compatible units. Use the full cost including applicable fees. If only a partial gift is offered and the budget is unknown, affordability remains unknown. A check on a stated reserve requires a source for the reserve. A hypothetical limit belongs to a separate process configuration. An offer of a smaller amount cannot itself supply either value.

An actor's stated minimum is context. A task's instruction to enforce that minimum is process. A default, a general practice and a personal statement can all coexist. The domain routine must specify whether any of them applies in the present scope, and disclose any precedence it assumes.

### Processes are named, typed functions

A routine declares its required fields, optional fields, parameters and their sources, conditions for use, returned value, missing-data behavior and stopping rule. A task links these routines by role. It can use a result as another routine's input, call several routines on the same menu or choose a branch on a known condition.

~~~text
shared.considerCommitment(menu, condition, benefit, policy)
  tests      = interpret(condition, policy.treatment)
  eligible   = screen(menu, tests.binding)
  if eligible.stops then return eligible.result
  caution    = compare(eligible, tests.advisory)
  gain       = compare(eligible, benefit)
  return resolve(eligible, [caution, gain], policy.priority)
~~~

The interpretation step returns a binding test, an advisory test or neither. A particular condition can play only one role per reading. An absent test contributes no reason. Each comparison must test the same predicate on every eligible alternative. A hard exclusion stays excluded. A soft comparison can narrow a menu and retain ties. A failed prerequisite never becomes a positive reason for an unrelated action.

| Domain routine | Bind to the shared check | Domain-specific follow-up |
|---|---|---|
| `giving.respondToOffer` | Committing money now, an actor's review condition, whether the review is complete | Compare the expected contribution to a goal against retained resources if the corresponding premises exist. |
| `purchase.evaluateOffer` | Buying now, a buyer's inspection requirement, whether inspection is complete | Compare suitability and cost in the stated units. |
| `relationships.respondToInvitation` | Accepting now, a timing condition the actor applies, whether it holds | Consider company, availability and earlier commitments in the relevant time window. |

A domain can add operations for its own concepts, such as computing a remaining balance from a transfer and fee. Such a calculation needs typed inputs, a definition, a result and checks. It cannot inspect case identifiers, source pointers, arbitrary option names or the answer. A task may combine domains through explicit bindings. Imports cannot silently override one another.

**Keep alternatives to a theory separate from reasons within it.** Within one reading, reasons may be collected or ordered. Across incompatible readings, return one trace each. Choose the primary routine before evaluation, or report all readings without picking a winner. When reporting robustness across a declared family, show the intersection and union of surviving options alongside every incomplete branch. A common survivor need not be a unique choice in any branch.

Use a finite, acyclic call graph for one decision. Express repeated updates as a fold over the available history or an explicit bounded search. A bound hit means the search was truncated. The library can form arbitrarily many finite combinations without giving the runner an unlimited search for a match.

## One check across domains

Ask whether taking the action now would violate a condition. First classify the condition by its source and effect. Physical impossibility removes the action from the execution menu. An actor's explicit “only if” can bind the model of their intention. A third-party norm alone establishes neither impossibility nor compliance.

For a binding condition, an option outside its scope passes **this test only**. An option within scope passes when the condition is met, fails when known unmet and stays pending when unknown. Unknown scope is also pending if it could change eligibility. A known failure is sufficient for exclusion. Passing simply permits further comparison. This generalizes the current [prerequisite operation](../../lib/decision-principles/DecisionPrinciples/Requirement.lean#L46-L55).

| Existing example | What the new contract should do | What would be an error |
|---|---|---|
| [Satp2to](../../learning/lean-core/behavior-v1/EVIDENCE.md#satp2to), dating before finalization | Under the reported personal condition, dating immediately fails and waiting remains. Marking the condition satisfied releases the restriction. | Treat the later paperwork as earlier evidence or count “security” from the same sentence as independent confirmation. |
| [PFG-15830](../../pages/pfg_turns.psv#L17-L23), learning about a charity | Keep a review plan as a possible soft reason. Test giving it precedence in a named branch. Keep the later explicit requirement outside the forecast. | Call K a commitment to wait and then give, or turn the plan into an observed veto. |
| [E50](../../lib/decision-principles/studies/narrative-review/cases.psv#L10), buying a used bicycle | Preserve uncertainty about condition and access. Treat an inspection as evidence of inquiry. A binding inspection standard remains unestablished. | Infer a rejection from the question. There is no answer to score. |
| [Samkcf2](../../lib/decision-principles/studies/standards-transfer/cases.psv#L38), building in a shared space | Keep permission and physical possibility distinct. Predict compliance only under a supported condition or a named hypothesis. | Remove construction just because the group required permission. The account reports that building took place. |

These are proposed checks on familiar development cases. No behavioral gain is claimed.

## The same contract handles quantitative decisions

For a gamble, bind an action to a finite set of outcomes, an actor's probability distribution and a utility scale. Compute `EU(a) = Σ p(o | a) × u(o)`. The distribution must be complete, nonnegative and sum to one. Compare scores on the same scale across actions. Linear utility in points is a model choice. Missing probabilities leave the ordinary comparison incomplete. Inconsistent masses are invalid. A separate routine can compare a set of admissible distributions.

[Participant 103, block 2](../../lib/decision-principles/studies/foundations/Example.lean) had P paying 39 with chance 0.1 and 13 otherwise. C paid 4 or 31 with undisclosed probabilities. These are the [saved Lean comparisons](../../lib/decision-principles/studies/foundations/README.md#a-choice-with-a-checkable-reason).

| Shared routine with linear utility | P | C | Result |
|---|---:|---:|---|
| Expected points with stated probabilities only | 15.6 | Unknown | Incomplete |
| Split remaining probability equally | 15.6 | 17.5 | C |
| Use the least favorable allocation of remaining probability | 15.6 | 4 | P |

The participant pressed C. This distinguishes the last two predictions for this trial without identifying the person's beliefs. A useful control supplies the missing probabilities directly. With a complete distribution, both completion routines should reduce to ordinary expectation.

### From history to a next decision

In [Sak03jb](../../lib/decision-principles/studies/follow-through/README.md#two-invitations), prior unpleasant outings concern one group. The first menu included a separate friend. An hour after declining both invitations, the writer initiated contact with that friend. A routine that always avoids going out failed on the later action. Avoiding a particular group was compatible with both responses but did not uniquely predict the first. A new initiative also changes the opportunity. It would be misleading to record an identical offer twice.

## What each run returns

Show the surviving keys and the state together. Keep the evidence status of each premise independent of the result.

| State | Meaning |
|---|---|
| Unavailable / required | No option passes, or only one qualifies with eligibility settled. A forced option earns no preference credit. |
| Incomplete | A material eligibility question or required operand remains unknown. Show the missing fields and any surviving possibilities. |
| No reason / tie | No applicable comparison distinguishes options, or a complete comparison establishes equal best results. Keep these diagnoses distinct in the new trace. |
| Conflict | Active reasons favor different options without a justified order. Preserve the opposed paths. |
| Single | One option survives the comparisons. Identify the assumptions on which it depends. |

Type errors, contradictory settings and priority cycles are validation failures. A deliberate deferral is an action only when it belongs to the menu. An absent record is an unscored run. These are all different from an undecided prediction.

Each step records its routine version, input references, parameters, intermediate values for each option, unresolved premises and result. The case page presents source, bound context, actual Lean steps, surviving actions and then the comparison. For each apparent match, show whether independent evidence supports the deciding premise and whether a rival explanation survives.

### What the reviewer returns

Attach a review to a specific context and trace. Use the [six requirements](README.md#use-decision-quality-to-decide-what-to-examine) to inspect the connections from frame to action. Each finding links a material claim to its source, representation, time, relevant trace step, consequences of changing it and any open question. Record evidence support and representation separately. A faithfully marked unknown can be preferable to a precise unsupported value.

The [existing frame and episode types](../../lib/decision-principles/DecisionPrinciples/Foundations/Representation.lean#L5-L40) capture purpose, perspective and scope, then distinguish choice, execution and outcome. Keep readiness to implement separate from earlier obligations. Only use [`weakestLink`](../../lib/decision-principles/DecisionPrinciples/Foundations/People.lean#L36-L46) when all six assessments have been justified on a common scale. [`weakestLink_meets`](Composition.lean) proves that a threshold is met exactly when every component meets it. An unassessable link stays open. The [Easter review](decision-quality.md) uses no numerical ratings.

To improve a decision, identify the uncertainty that could change a material comparison, determine whether it can be resolved in time and weigh the likely benefit against the cost of delay. To improve the library, identify the first failing source binding or inference and test the smallest revision on fixed evidence. Keep any revision prompted by a known answer in development.

## Implementation sequence

1. **Adapt one context.** In a new experiment, retain the current seven input views as compatibility outputs. Represent their common evidence once, with separate mappings for alternative routes, priorities and meanings. Keep the original source, target records and frozen studies unchanged.
2. **Extract one routine.** Use the existing Lean eligibility, comparison and priority operations through a versioned interface. Separate the study's list of rival policies from the reusable library. Start with the four cases above. The translator supplies source facts only when no codes exist. Python validates and presents them. Lean interprets the facts, generates candidate chains and runs them.
3. **Test independently.** Rename keys, permute display order, remove a clue, change its speaker, move it past the cutoff, give a rival the same advantage, change the recorded answer, and change one process setting. Only a separately sourced search order may affect order-sensitive routines. For order-independent ones, permuting the menu must preserve the result up to the same permutation.
4. **Promote cautiously.** Add a new primitive only after showing an inference that existing compositions cannot express faithfully. Require clear types, assumptions, a counterexample, behavior under missing data and a testable invariant. Apply the [fresh-group transfer standard](../knowledge-library-plan.md#5--test-rules-across-domains-before-expanding-the-library) to behavioral claims. Keep an unreplicated convention local to its domain.
