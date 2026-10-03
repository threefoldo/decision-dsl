# functional-v0.6: concepts and reasoning-rule discovery

2026-10-02. **The design is Norman's "DecisionDSL: Concept and Reasoning Rule Discovery Architecture"** (pasted
2026-10-02; the paste ends partway through its §17). He said: "Make it v0.6, which is quite different from previous
versions", and "The idea I pasted before contains the general design. Don't rely only the paper."

Each section below takes one part of the paste (its section numbers in brackets) and says how v0.6 builds it. The
AI-Newton paper (arXiv:2504.01538) is a supporting reference only (§12 below).

His answers before building:
- the 4814 walk-through is the idea;
- support / oppose / outweigh are **not seeded**, and only the discovery engine may propose them;
- candidate concepts come from **enumerative search** over primitives, not from the LLM.

## 1. Purpose and first milestone [paste §1, §17]

Observed context → **? reasoning process ?** → observed conclusion. The person's internal trajectory is not
observable. The LLM is limited to semantic extraction, and it does not invent the reasoning.

First milestone: **at least one plausible, executable, reusable reasoning program per decision** that turns the
observed context into the observed conclusion.

Later stages:
- several candidate programs per decision;
- comparison of the alternatives;
- process evidence;
- coverage of the major reasoning families.

Outcome correctness is kept apart from process plausibility [§17]. Two programs that both reach the stated choice
are both reported, and neither counts as the person's reasoning because it reaches the choice.

## 2. Three layers [paste §2]

Semantic observations → functional concepts → reasoning rules.

| layer | answers | example (from the paste) | example (PersuasionForGood) |
|---|---|---|---|
| observation | what the evidence states | `requires_relocation(JobA)`, `prefers(Alice, family_stability)` | `(needed-for task-pay essentials)` at turn 12, "I also need the money for gas" |
| concept | what reasoning-relevant property can be computed from the observations | `family-disruption(person, option)` = high if relocation and settled children | `condition-met(person, option)`: a condition the person set was answered, then approved, in that order (4814) |
| rule | given these conditions, what inference or reasoning operation comes next | `IF preference(P,X) AND option-threatens(O,X) THEN oppose(P,O,X)` | `IF condition-met(P,O) AND serves-a-want(O) THEN choose O` |

**The rule library is the intellectual centre** [§2]. Concepts exist to make good, reusable rules possible [§3].

## 3. Architecture [paste §4]

```text
text → LLM extractor → semantic data store → concept library → rule library → reasoning search
     → predicted conclusion → compare with the observed one
         match   → simplify, validate
         failure → discovery engine → new rule | rule extension | new concept → search again
```

## 4. Semantic observations [paste §5]

**Ontology.** The paste's kinds, merged with the kinds Norman settled on 2026-09-30:

| kind | from | example |
|---|---|---|
| event | paste, Norman | `offered(Alice, JobA)`; "I cancelled it" |
| state | paste, Norman (all feelings are states) | `children_settled(...)`; "I feel good about this" |
| preference | paste, Norman (wants are preferences) | `prefers(Alice, higher_income)`; "I'd rather donate locally" |
| belief | paste, Norman (general views) | |
| statement | paste, Norman (choice, judgment, reason, claim) | "Maybe you are getting something if I donate, but no" |
| goal | paste | what the person is trying to achieve |
| relation | paste | between entities ("my own grandchildren") |
| option | paste | the options and their properties (scenario) |
| action | paste | what the person does in the conversation (asks, changes the subject) |
| habit, bias | Norman | "every year I give to St Jude" |
| time | paste | the turn of each observation |
| conclusion | paste | the observed choice: the target, never an input |

**Observations, not inferences.** "Alice values family more than money" is not written unless it was said. It is a
candidate inference, and the search may derive it [§5].

**The store is richer than any program.** The store keeps every observation, including ones no current rule or
concept reads, because discovery searches over it. Norman's rule "anything in the program should be usable by
chains" applies to the program, which holds what a found chain uses. The vocabulary is controlled: a new observation
predicate is named generally, so it can recur across decisions.

## 5. Concepts as functions [paste §6–§8]

**Definition [§6].** A concept is an executable function `C : X1 × … × Xn → Y`. Its inputs are observations,
entities, context, other concepts and intermediate reasoning states. Its value is boolean, categorical (`'high`,
`'low`) or numeric (an amount, a count, a difference). In the DSL:

```racket
(define-concept condition-met (person option)
  (says "the person set a condition, the other side answered it, and the person then approved")
  (and (exists (asks-about person ?c) (at ?t1))
       (exists (claim ?other ?c) (at ?t2))
       (exists (approves person option) (at ?t3))
       (before ?t1 ?t2) (before ?t2 ?t3)))
```

The runtime evaluates each concept over a decision's store, and adds `(condition-met person donate-a-little #t)` or a
value, which rules read.

**Hierarchy [§7].** Every concept records its level. Higher levels may use lower ones, so it forms a graph.

| level | what | examples |
|---|---|---|
| 0 | observational primitives: data, not discovered | `needed-for`, `asks-about`, a choice |
| 1 | local functional concepts | amount of an option, a request named an amount |
| 2 | relational concepts | an option serves a goal; a condition was satisfied; one statement is consistent with a belief |
| 3 | reasoning concepts | benefit, cost, risk, acceptability, dominance of one option over another |
| 4 | process concepts | consider, retrieve, eliminate, compare, revise a belief, commit |

**Primitive vocabulary [§8].** Concepts are compositions of exactly these primitives, which the DSL implements:

| group | primitives |
|---|---|
| selection | `match` `filter` `select` `exists` `forall` `count` |
| comparison | `equal` `compare` `greater-than` `less-than` `difference` |
| time | `before` `after` `during` |
| relation | `supports` `conflicts` `satisfies` `violates` |
| logic | `and` `or` `not` |
| aggregation | `aggregate` `sum` `weighted-sum` `max` `min` `threshold` |

Candidate generation is program synthesis over this vocabulary, not natural-language brainstorming [§8].

## 6. Reasoning rules and rule families [paste §9–§10]

Rules operate on observations, concepts and intermediate reasoning states, and may invoke concepts [§9]. The initial
library is the v0.5 library: limits, wants, what the person will not take, and the choice.

**Rule families [§10]** are the substrate from which rules are discovered. Each family is a rule template with slots
for concepts:

| family | template | in v0.6 |
|---|---|---|
| elimination | violates a hard constraint → remove from consideration | seeded (v0.5's `cannot-pay`, `the-one-they-would-take`) |
| threshold | value above an acceptable level → reject | template for discovery |
| comparison | value(A) > value(B) → prefer A | template |
| dominance | A ≥ B on every relevant dimension and > on one → prefer A | template |
| aggregation | several consequences → aggregate | template |
| causal inference | A causes B, and B threatens G → A threatens G | template |
| belief update | new evidence conflicts with a belief → revise it | template |
| support | X promotes a preferred state → support X | template, **not seeded** (Norman) |
| conflict | X threatens a preferred state → oppose X | template, **not seeded** |
| outweigh | support and oppose, with importance → reject | template, **not seeded** |

## 7. Reasoning reconstruction [paste §11]

Search for programs `P(C) = Y`: concept evaluations and rule applications from the observed context to the observed
choice. It uses the v0.5 search:
- chains;
- the person's statements as constraints;
- the strongest chains ranked first (Norman, 2026-09-30).

## 8. Discovery through failure [paste §12]

A **failure** is a decision where no program reaches the observed choice. The engine searches in increasing order of
theoretical cost:

1. **Alternative existing rules:** another combination of known concepts and rules. The search does this.
2. **Rule composition:** known rules composed differently, for example a chain the search bounds prevented.
3. **Rule extension:** a minimally modified existing rule, with one condition relaxed, one alternative condition
   added, or one family template instantiated with known concepts.
4. **Concept discovery:** a new function over the observations, enumerated from the primitives (§5). The size bound
   is raised only when nothing smaller works.

A concept or rule is created because it repairs an explanatory failure [§12].

## 9. Evaluating concepts [paste §13–§14]

Find `F` with `(T + F)(C) = Y`, of least needed complexity, that improves reconstruction **beyond this case** [§13].
Each candidate is run on every decision and scored on the paste's six dimensions [§14]:

| dimension | measured as |
|---|---|
| explanatory gain | previously unexplained decisions now reconstructed |
| reuse | rules and programs that use it, and decisions where it holds |
| generalization | gain on held-out decisions, not used to propose it |
| compression | how far it shortens rules: patterns it replaces |
| complexity | number of primitives and conditions |
| redundancy | equal to an existing concept on every decision; then merge or reject |

`Score(C) = α·EG + β·Reuse + γ·Generalization + δ·Compression − λ·Complexity − μ·Redundancy`. The weights stay
experimental, not psychological claims [§14]. The scores are reported per dimension, and acceptance is first set as a
minimum: gain of at least 1, reuse in at least 3 decisions, no new contradiction of a stated choice, and not
redundant. Accepted concepts are listed for Norman's review.

## 10. Rule discovery and rule evaluation [paste §15–§16]

**Discovery [§15].** Once several decisions have programs, look for shared structure among them: the same concepts
leading to the same kind of conclusion. Propose a rule for that structure, then generalize. The path runs from
case-specific program, to shared pattern, to domain rule, to general reasoning rule.

**Evaluation [§16]:** `Score(R) = α·Coverage + β·ReconstructionAccuracy + γ·Transfer + δ·Compression − λ·Complexity`.

| dimension | measured as |
|---|---|
| coverage | decisions where it can fire |
| reconstruction accuracy | when it fires, how often the program reaches the stated choice |
| transfer | across people, scenarios and wordings; held-out decisions |
| compression | narrower rules it replaces |
| complexity | predicates, concepts, branches, parameters, exceptions |

The library checklist (quality and MECE, `decision-library-update`) applies to every accepted rule.

## 11. Build

- **Runtime:** `lib/representation/functional-v0.6/`. This is v0.5's search plus:
  - `define-concept`, with the primitives of §5 and concept values;
  - the observation store;
  - rule-family templates.
- **Discovery engine:** stages 3–4 and the scoring of §9–§10, with enumerative search.
- **Data and notebooks:** `learning/notebooks/decision-dsl/functional-v0.6/`. The 20 PersuasionForGood decisions,
  with observations extracted afresh into the store in the ontology of §4. Some are held out, for generalization and
  transfer.

## 12. Supporting reference: AI-Newton (arXiv:2504.01538)

Review: `learning/reference/ai-newton-review/REVIEW.md`. The paste's analogy table [§3] comes from it. Points the
build takes from the paper, all of which fit inside the paste's design:
- **Plausible reasoning extends a failing law by adding a term.** Hence stage 3 also adds an alternative condition,
  not only relaxes one.
- **A quantity conserved across an experiment becomes a concept.** Hence concepts also come from patterns that recur
  across programs, which is the paste's compression [§14.4].
- **Intrinsic concepts are defined by their measurement procedure.** Hence a concept about a person records which
  observations define it.
- **Simplest experiments and smallest expressions first (era control).** Hence the size bound is raised only when
  nothing is found.

What does not transfer:
- controlled-variable analysis, because a decision cannot be re-run;
- a numeric noise model;
- a known set of laws to rediscover.

## 13. Built and validated (2026-10-02)

**Built:**
- **Runtime** `lib/representation/functional-v0.6`:
  - `define-concept`, with boolean, categorical and numeric values, and `or` branches;
  - the primitive vocabulary of §5: `at`, `before`, `after`, `during`, `count`, `sum`, `max`, `min`,
    `weighted-sum`, `aggregate`, `threshold`, `difference`, `compare`, `equal`, `forall`, `supports`, `satisfies`,
    `violates`, `conflicts`, `not`, `and`;
  - the observation kinds goal, relation and action;
  - concepts may read judgments.

  55 tests pass: v0.5's 45, plus 46–55.
- **Library:** `observations-v1` (the vocabulary; 48 predicates proposed by extraction were accepted), `rules-v1`
  (v0.5's rules), `giving-v1`, `pfg-donation-v1` and `discovered-v1`.
- **Data** (`learning/notebooks/decision-dsl/functional-v0.6/`):
  - the 20 decisions of v0.5 as the **discovery set**, with observations extracted afresh;
  - **20 held-out decisions** nobody had read (seed 20261002), taken through every step: evidence, functions,
    observations.
  - Manager decisions are in `decisions.jsonl`. The builder logged 17 corrections (`build-log.txt`).
- **Engine** `discover.py`:
  - baseline;
  - stage 3, rule extension (drop a condition, or substitute an observation predicate);
  - stage 4, concept discovery: joint generalisation of 1–3 observation atoms, time order, a Python pre-filter
    requiring reuse in 3 or more decisions, then the runtime;
  - scoring on all discovery decisions;
  - greedy acceptance;
  - held-out evaluation, and §15 rule sequences.
- **Notebook:** `01_concepts_and_discovery.ipynb`.

**Validation:**

| | discovery (20) | held-out (20) |
|---|---|---|
| decisions with a stated choice | 19 | 16 |
| explained before discovery | 18 | 14 |
| explained after | 19 | 14 (10055, 10225 still fail) |

The two accepted candidates:
- **Design run** (stage 3 before stage 4): `double-a-wanted-gift~without-serves-a-want`, "an offer to match makes an
  affordable option worth taking".
  - On the discovery set: gain 1 (4814), reuse 3, accuracy 0.75.
  - On the held-out set: it fires in 3 decisions, with 4 chains agreeing and 2 contradicting.
  - In 4814 its chain rests on an event after the choice.
- **Concepts-only run:** `c-cf832b`, "asked about the charity, and did something".
  - On the discovery set: gain 1, accuracy 0.75.
  - On the held-out set: both of its chains contradict the statement, so it **does not generalise**.

**What the validation shows**, and the changes it points to (for Norman):
1. **"Explained" is too easy, so failures are rare** (1 in 19). Count a decision as a failure also when its strongest
   chain is implausible (§17).
2. **Acceptance must use generalisation.** Hold out part of the discovery set, and require gain there.
3. **The observation vocabulary fragments across agents,** so the 4814 concept "asked, answered, then feels good"
   holds in fewer than 3 decisions. Merge equivalent predicates after extraction, or fix the list of moments that
   recur.
4. **A repair should be clean:** no event after the choice.

## 14. Stricter acceptance, re-run (2026-10-02; notebook `02_stricter_acceptance.ipynb`)

The four changes from §13 were made:
- a failure is a stated choice that no **clean** chain reaches;
- a repair must be clean;
- acceptance requires generalisation on a 6-decision validate fold (14 to propose from);
- 8 equivalent predicates are merged (`vocabulary-merges.json`).

**Result:** one failure in the propose fold, 8302. Clean explanations on the discovery set went from 16 to 17, and none
was lost.

**The accepted rule means nothing.** It is `not-without-what-they-require` with "requires" replaced by "moved by a
need".
- It passed validation: 4 chains agreeing, 1 contradicting.
- On held-out decisions, **all 10 of its chains contradict the stated choice**.

The manager removed it, so `discovered-v1` is empty.

**Next:** argument types on predicates, so that rule extension substitutes only like for like. Also more decisions
for validation.

## 15. Argument types, and keeping a rule's exceptions (2026-10-02; notebook `03_argument_types.ipynb`)

- **Argument types.** Every predicate declares `(args ...)`, using the types agent, option, goal, resource, property,
  amount and topic. 116 predicates are typed. A variable used as two different types makes a rule or concept invalid:
  the runtime rejects it (test 56), and the engine never proposes it.
- **Exceptions kept.** A substitution is rejected when it leaves an exception `(no (D ...))` that only the replaced
  predicate could conclude.

**Re-runs from the same starting library:**

| run | accepted | held-out chains, agree / contradict |
|---|---|---|
| 02 | `not-without-what-they-require~via-moved-by-need` (mixes types) | 0 / 10 |
| 03a, types only | `not-what-comes-second~via-moved-by-need` (cuts off its exception) | 0 / 10 |
| 03b, both checks | nothing | — |

**Conclusion:** both checks remove only what held-out decisions show to be wrong. With 14 propose decisions and one
failure, nothing generalises, and the 6-decision validate fold is too small to catch bad candidates on its own.
Discovery needs more decisions.

The skills are updated: library checklist item 19, and the `args` field on proposed predicates in the observation
instructions.

## 16. Reasons that answer the choice (2026-10-02)

Norman: "count the reasons that answer the refusal". In 8302 the person refused at turn 6 ("No. Not at this time.")
and explained only when challenged: "The struggle is real" (turn 8), "I also donate from time to time. Just not doing
it right now." (turn 10). Every chain reaching "give nothing" used those later words, so none was clean, and no rule
or concept could repair it.

- **Runtime:** a reason the person states for the binding choice, `(reason (for E) ...)`, counts from the choice it
  answers: its item is listed neither as said nor as voiced after the choice (test 57).
- **Extraction:** OBSERVE.md asks for reasons given in a later turn that explain a choice; small talk, questions and
  new topics after it are not reasons. A reasons-only pass added them to the 40 earlier records.
- **Found on the way:** OBSERVE.md's predicate list had been empty since argument types (§15): the generator's pattern
  did not allow `(args ...)`. It now does, shows the types, leaves out merged-away names, and refuses an empty list.
  Step 4 for the new held-out set was redone with the list.

## 17. More samples: 40 to learn from, 20 new held out (2026-10-02; notebook `05_more_samples.ipynb`)

The 20 decisions held out so far joined discovery (`discover.py --sets 2`: 28 propose, 12 validate); 20 new decisions
(seed 20261004) went through the three extraction agents and are held out. The starting library explains all 18 new
ones with a stated choice by a clean chain; on the 40, 30 of 35.

Three runs, each acceptance undone by the manager:
- **4, 4b:** a rule extension that drops the one condition about the person ("wants it served", "values it") holds for
  everyone; it passed the 12-decision validate fold and agrees 20 / contradicts 17 on the new held-out set. The engine
  now requires an extended rule to read the person (an observation, something derived from one, or a defined
  concept; 4b's check took the undeclared domain fact `kind-of` for a concept). 34 such drops are rejected.
- **4c:** `a-named-request` with "the person is considering O" for "someone asks for O" (held-out 4 agree / 1
  contradicts). Its chains claim an ask nobody made, and the "considering" items are mostly the choice said tentatively
  first, so it explains a choice by its own hedge.

Open: hedged declarations are written as `considers` by some agents and as choices by the manager (17850, 19247);
failures in the validate fold (4814, 10225) are never proposed from; a substitution can keep a conclusion that no longer
fits.

## 18. Considerations, and a substitution keeps the kind (2026-10-02; notebook `06_considerations.ipynb`)

Norman, answering notebook 05: a hedged declaration ("I am thinking I may donate a little") is a **consideration**,
not a choice; and the engine should stop a substitution whose conclusion no longer fits.

- **Extraction:** `(considers person OPTION)` (a preference) or a deferral for "maybe I'll donate $.50", "How about
  .50?", "Can I donate $.30?", "I might donate something down the road". A commitment with a check-question ("20
  cents for now agreed, o.k.?") and a firm gift of hedged size ("I will make a donation, however it might be small")
  stay choices. Four statements changed (17850, 19247, 19183 lose their stated choice; 15226 keeps a firm one).
- **Engine:** a substitute condition must have the same argument types **and the same kind** as the one it replaces.
  Every substitution the manager undid crossed kinds: asks-for (event) → considers (preference), run 4c; requires and
  puts-first (preference) → moved-by-need (state), runs 2 and 3a.
- **Run 4d** accepted a concept, "the person is considering O", feeding `serve-a-wanted-goal`: take an affordable
  option the person is considering. It repairs 12935, loses nothing, and on the 20 new held-out decisions fires in 4
  with 4 chains agreeing and 1 contradicting. **Kept**, the first discovered rule kept; flagged for Norman's review.
