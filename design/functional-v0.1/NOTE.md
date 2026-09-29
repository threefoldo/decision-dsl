# functional-v0.1: rules with conditions and actions, and a search that chains them

2026-09-28 · Norman's direction, after process test 03 was stopped · **functional-v0.1**: design and implementation share this name; a change is a new version (functional-v0.2, …) · implemented in [lib/representation/functional-v0.1](../../lib/representation/functional-v0.1/) (19 conformance tests; the three conversations of §3 are `examples/`)

## 1. What went wrong in grammar v0.4, on one conversation

Conversation 1154 (PersuasionForGood, process test 03, wave 3). The persuadee says:
- turn 3: "No thank you. I donate to other organizations on a yearly basis already."
- turn 6: "Grinding it out to make all ends meet."

The v0.4 program tried five rules, and the first one that answered decided:

```racket
(try explicit-refusal-wins            ; refusal-language = explicit-no  →  give-nothing
     polite-decline-or-delay
     financial-strain-blocks-giving   ; money-worry = expressed         →  give-nothing
     amount-trumps-worry
     side-with-the-group)
```

A v0.4 rule is **an expression that returns an option**. So:
- **Choosing a rule is choosing the answer.** Once the rule is in the list, the choice is made. The search only
  reports which listed rule answered, and it has nothing to search.
- **Every path is one rule,** from a fact straight to an option. There is no chain from the person's situation
  through intermediate conclusions.
- **The rules are about donation** ("financial-strain-blocks-*giving*"), so nothing can be shared with another
  decision.
- **The person's statement of their choice becomes its own reason.** Across the 160 wave-3 programs, 134
  predictions came from one rule reading that statement: 118 from `commit-to-explicit-amount` (a named amount
  means donate) and 16 from `explicit-refusal-wins` (a no means give nothing).

Foundation v2.4 asked for more than this. Its example path runs through several rules: {income bracket → group
price fact → R1, household size → R2, commute → R3}. Grammar v0.4 records the gap itself: "A candidate still uses
one rule. Rule combinations are written inside library rules."

## 2. The change: a rule has conditions and actions

```racket
(rule essentials-first
  (says "Something needed for essentials is not free to spend on anything else.")
  (source "illustrative: functional-v0.1")
  (when (needed-for ?r essentials))
  (then (add (not-free ?r))))
```

- **Conditions** (`when`) are patterns matched against what is currently known: the person's facts and
  preferences, the options and their properties, general facts in the library, and everything earlier rules have
  added. `?r` is a variable. A rule fires once for every way its conditions can all be met.
- **Actions** (`then`) either **add** a fact, which later rules can match, or **choose** an option. Only a
  choose action ends a chain.
- **The search** is the set of chains of firings that end in a choose action. Different chains are rival
  accounts. A condition that cannot be met blocks a chain, and the search reports which condition blocked it.

**Rules are functional, and they are not extracted (Norman, 2026-09-28).** A rule states a function that
applies in many situations: "something needed for essentials is not free to spend" holds for a donation, a
purchase or a loan. So it is general by nature, not about one person or one situation. Extraction from a
conversation produces **only facts and preferences**. The rules live in one library, maintained separately and
shared by every program. Only then can the search mean something: the same rules meet different facts, and
different chains come out. If each extraction wrote its own rules, no rule would ever be shared, and a rule would
be the per-person shortcut that v0.4 turned into.

A program still describes one decision and nothing else. It holds facts (each with the person's exact words and its
evidence id), preferences, options and their properties, and the library it uses. It contains no rules, no
order and no steps.

## 3. Three conversations by hand

The library used here, `general-v1`, is written without any word about donation, charity or money. Domain words
appear only as constants in a program, such as `task-pay` and `helping-children-abroad`.

The rules are in [general-v1.dsl](../../lib/representation/functional-v0.1/library/general-v1.dsl). There are
eleven, and each is small:

| Rule | When | Then |
|---|---|---|
| essentials-first | `(needed-for ?r essentials)` | add `(not-free ?r)` |
| large-part-is-not-free | `(not-free ?r) (part-of ?p ?r) (no (small ?p))` | add `(not-free ?p)` |
| cannot-pay | `(option ?o) (costs ?o ?r) (not-free ?r)` | add `(ruled-out ?o)` |
| already-covered | `(contributes-regularly person ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k)` | add `(need-met ?g)` |
| no-reason-to-pay | `(option ?o) (serves ?o ?g) (need-met ?g)` | add `(ruled-out ?o)` |
| moved-outside-the-setting | `(moves-action-later person ?o)` | add `(ruled-out ?o)` |
| affordable-if-free | `(option ?o) (costs ?o ?r) (no (not-free ?r))` | add `(affordable ?o)` |
| reason-from-a-valued-goal | `(option ?o) (serves ?o ?g) (values person ?v) (kind-of ?g ?v)` | add `(has-reason ?o)` |
| reason-from-a-peer | `(takes ?p ?o) (same-situation ?p person) (option ?o)` | add `(has-reason ?o)` |
| take-an-affordable-option-with-a-reason | `(has-reason ?o) (affordable ?o) (no (ruled-out ?o))` | **choose** `?o` |
| the-only-option-left | `(only-remaining ?o)` | **choose** `?o` |

An earlier draft had two large choice rules, `serve-a-valued-goal` and `follow-a-peer`. Each checked a reason, the
cost and the rule-outs in one step. Running them produced one-step chains, the same shape v0.4 had. Splitting them
into a reason, affordability and a choice makes those steps visible, and lets each part be reused.

### 1154: two chains, both to give nothing

| Fact | Exact words | Evidence |
|---|---|---|
| `(needed-for task-pay essentials)` | "Grinding it out to make all ends meet." | E6 |
| `(contributes-regularly person charity)` | "I donate to other organizations on a yearly basis already." | E3 |
| `(values person helping-children-abroad)` | **unknown**: nothing in the conversation | — |

Options: `donate` costs `task-pay` and serves `helping-children-abroad`; `give-nothing` costs `nothing`. World
fact, stated in the program so that the library stays free of domain words: `(kind-of helping-children-abroad charity)`.

| Chain | Firings | Ends in |
|---|---|---|
| A | essentials-first (task-pay not free) → cannot-pay (donate ruled out) → the-only-option-left | give nothing |
| B | already-covered (need met) → no-reason-to-pay (donate ruled out) → the-only-option-left | give nothing |
| — | no reason to donate can be derived: reason-from-a-valued-goal needs `values`, which is unknown | — |

"No thank you." is used by no rule. It is what the chains have to reproduce, so it checks them.

What-ifs are now answered by the search, not written down in advance:
- remove `needed-for`: chain B still reaches give nothing;
- remove both facts: nothing rules donate out, but no reason to donate can be derived either. The search reports
  that `reason-from-a-valued-goal` needs `(values person ?v)` and does not guess.

### 2083: rival chains to different choices

Summary: the persuadee refuses at first, objects that the charity helps children abroad rather than at home, and
says "if I wasn't living paycheck to paycheck I would not be doing them". The persuader says "I'm in the same boat"
and then "I will donating a dollar". The persuadee ends with "I will donate .12".

| Fact | Exact words (turn) |
|---|---|
| `(needed-for task-pay essentials)` | "if I wasn't living paycheck to paycheck I would not be doing them." (6) |
| `(puts-first person own-country)` | "it should be helping our own" (4) |
| `(values person helping-children)` | "Your right, but every little bit helps!" (7) |
| `(same-situation persuader person)` | persuader: "I'm in the same boat. I need the money too." |

| `(takes persuader donate-a-little)` | persuader: "Despite all, I will donating a dollar." (a dollar of the two) |

Options: `donate-all` costs `task-pay`; `donate-a-little` costs `small-part`, with `(part-of small-part task-pay)`
and `(small small-part)`; `give-nothing`. Both options serve `helping-children-abroad`, and the program states
`(kind-of helping-children-abroad helping-children)`. For a two-way outcome, both donate options count as
**donate**.

| Chain | Firings | Ends in |
|---|---|---|
| A | reason-from-a-peer (the persuader, in the same situation, takes donate-a-little) → affordable-if-free (its small part stays free: large-part-is-not-free does not fire on a small part) → take-an-affordable-option-with-a-reason | donate a little |
| B | reason-from-a-valued-goal (donate-a-little serves a kind of helping-children) → affordable-if-free → take-an-affordable-option-with-a-reason | donate a little |
| — | donate-all has a reason too, but is not affordable: essentials-first makes task-pay not free, and cannot-pay rules it out | — |
| — | the-only-option-left does not fire: donate-a-little and give-nothing both remain | — |

Here the needs-essentials fact does real work without deciding by itself. It removes the large option and leaves
the small one open.

`puts-first own-country` is used by no rule in `general-v1`. That is a **rule gap**: the person's strongest
objection has no rule to carry it. A reusable rule would read "a goal for another group ranks below the same goal
for one's own group". Adding it would create a rival chain toward give nothing, and the search would then have to
decide between chains ending in different options (section 5, question 1).

"I will donate .12" is again the check, not an input.

### 4365: the conditions do the work v0.4 skipped

Turns: "My pay? As in my weekly paycheck? Or are there any other payment options, as I have bills to pay." (4) →
"I will happily donate my whole payment for this task. :)" (5) → "You can send me the information with the email
you have on file for me. :)" (9)

| Fact | Exact words (turn) |
|---|---|
| `(needed-for weekly-paycheck essentials)` | "as I have bills to pay" (4), said about **the weekly paycheck** |
| `(values person helping-children-abroad)` | "I am so grateful there is a way for me to help financially!!!" (6) |
| `(moves-action-later person donate-all)` | "You can send me the information with the email you have on file for me." (9), **hypothesis**: it could also be a request for a receipt |

Options: `donate-all` costs `task-pay`. That is the relation "promised amount = task payment", which Codex's
review asks for in place of "unstated". `give-nothing` costs nothing.

My first version of this section listed A and B below as rivals in one search. The implementation showed that was
wrong: with the turn-9 fact present, `moved-outside-the-setting` rules donate-all out before
donate-all can be chosen, so one uncertain reading silently decides the case. A fact marked as a
**hypothesis** is therefore an assumption. The search runs with it and without it, and every chain says which it
needs.

| Chain | Firings | Ends in | Assumes |
|---|---|---|---|
| A | reason-from-a-valued-goal → affordable-if-free (task-pay is free: essentials-first fires on `weekly-paycheck`, which donate-all does not cost) → take-an-affordable-option-with-a-reason | donate all | turn 9 is **not** a postponement |
| B | moved-outside-the-setting (donate-all ruled out) → the-only-option-left | give nothing | turn 9 **is** a postponement |

Both chains use one fact about the person, so the prediction is a tie: **no answer**. The case turns on the reading
of turn 9, and the runtime says so instead of choosing.

v0.4 recorded this person as `money-worry = expressed`, and `financial-strain-blocks-giving` then applied to the
task payment. With conditions, the bills attach to the paycheck, and `cannot-pay` has nothing to match on
`task-pay`. The promise in turn 5 is not an input. It is what chain A has to reproduce. In test 01, firm promises
were kept 58% of the time, the base rate, so a promise alone is not a reason.

## 4. Semantics to implement (functional-v0.1)

1. **What is known:**
   - program facts, each with its words and evidence id;
   - preferences, which are facts such as `(values person ?g)`;
   - options and their properties;
   - general facts in the library;
   - facts added by rules.

   Each fact is **true, false or unknown**, and they are kept distinct. Codex's review found that v0.4 treats a
   known `#f` as unknown.
2. **Conditions:**
   - a pattern matches a known fact;
   - `(no P)` holds when P cannot be derived. It is evaluated only after every rule that could add P has finished,
     so the library must not contain a cycle through `no`. The library is rejected if it does;
   - a pattern over a person fact with no match **blocks** its chain and names what is needed. Person facts are
     open-world; world and derived facts are closed-world.
   - a fact marked `(hypothesis "the other reading")` is an assumption. The search runs once for every set of
     hypotheses held true (at most 6), and each chain lists the hypotheses it needs true or false. The prediction
     prefers chains that assume nothing.
3. **Actions:**
   - `add` only adds; nothing is retracted;
   - `choose` ends a chain.
4. **Search:**
   - compute everything the add-rules can derive, keeping every derivation;
   - collect every choose firing, each with its chain: the tree of firings and the facts they matched;
   - report the chains to each option, the chains that were blocked and on which condition, and what is unknown.
5. **Static checks, before anything runs:**
   - every predicate is declared in the library with its arity;
   - every variable in `then` is bound in `when`;
   - no bare symbol is ever read as true (another defect Codex found in v0.4);
   - only the selected chains are executed for the answer.
6. **The trace** is the chains themselves. Step 7 maps each matched fact to its evidence id, so a chain's label
   (evidence, hypothesis, unknown) comes directly from the facts it matched.

## 5. Open questions (decide before implementing)

1. **Chains to different options.** 2083 with the own-country rule has chains to both. Candidates:
   - report both and predict nothing;
   - prefer the chain using more of the person's own facts (Foundation v2.4's specificity);
   - declared rule priorities in the library.

   Whichever is chosen must be fixed before any outcome is read.
2. **Statements of the choice.** *Decided (Norman, 2026-09-28): a statement is never a fact, but it constrains the
   chains. A chain that contradicts the binding statement (the latest) fails and is excluded. If none agrees, the
   decision is unexplained.* Original question:  The note treats refusals, promises and stated amounts as **targets that a chain
   must reproduce, never facts a rule may read**. This removes the one-step jump that made 134 of 160 v0.4
   predictions. It also changes what is being predicted: the action, from the reasons, with the statement as a
   check. Confirm this.
3. **Preferences.** Is `(values person ?g)` enough, or do preferences need a strength that conditions can compare,
   for example to decide whether a valued goal justifies a cost?
4. **Where general facts come from.** `(kind-of helping-children-abroad charity)` and `(small small-part)` are
   library knowledge, not the person's. They need sources like rules do. Who holds a fact, and when it was
   available to the person, is Codex's review §3.

## 6. What changes in the pipeline

- **Steps 1–3:** no change. The evidence matrix and the functional specification carry over.
- **Step 4:**
  - Claude writes facts, preferences and option properties in the library's predicates, each citing its
    evidence;
  - statements of the choice go into a separate `targets` list;
  - a function "has an implementation" when its facts appear in some chain;
  - where no shared rule carries a function, Claude records a **gap**: the function, its facts, and what a rule
    would have to conclude. **Extraction never writes a rule.** Gaps are the input to library maintenance (below).
- **Step 5:** the program is facts, preferences and options only.
- **Step 7:** chains replace single rules. A function that favours an option but appears on no chain to it is
  unimplemented, as before.
- **What-ifs:**
  - Claude states the expected choice from the functions, before the search runs;
  - the search, not a hand-picked rule order, decides what happens.

  This removes the near-tautology found in wave 3, where what-ifs agreed 257 of 258 times.
- The skills `.claude/skills/decision-*` get the new step 4 when functional-v0.1 is implemented.

**Library maintenance is a separate process, not part of extraction.** It is codified in the skill
`.claude/skills/decision-library-update`, with the mechanical checks in
`lib/representation/functional-v0.1/check_library.py`. Every rule carries `(elsewhere "...")`: a decision in
another domain where it holds. A choice rule reads only derived predicates, so every chain has at least one step
before its choice.
- Its input is the gaps recorded across many conversations. It does not work from any single conversation's
  outcome.
- A rule enters the library only if it passes three tests:
  1. it names no domain, person or situation, only predicates and variables;
  2. it applies to decisions in at least two domains;
  3. it is reviewed and versioned, with a source.

  A new library version is frozen before any program that uses it is scored.
- `general-v1` was written by hand from the three conversations in §3. It is illustrative only, and the first
  thing the maintenance process should replace.

## 7. Next steps

1. Settle questions 1 and 2 in section 5.
2. Implement functional-v0.1 in `lib/representation/functional-v0.1/`, keeping v0.4 unchanged. Include conformance tests
   for the semantics in section 4 and for Codex's v0.4 probes
   ([GRAMMAR-v0.4-DESIGN-REVIEW.md](../process-v0.1/GRAMMAR-v0.4-DESIGN-REVIEW.md) §5).
3. Write `general-v1` properly, with sources. Run 1154, 2083 and 4365 as programs, and check that the runtime
   finds the chains in section 3.
4. Show the three in a notebook with the structure of `process-test-03/00_progress_and_pipeline.ipynb`: evidence
   → functions → facts → chains → trace.
5. Only then revise the pipeline instructions, and pilot on 20 new conversations, outcome-blind.
