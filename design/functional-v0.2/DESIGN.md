# functional-v0.2: universal rules, and case knowledge in categories

2026-09-29. Starts from Norman's review of Milestone 1. The literature behind the categories is in
[RESEARCH-case-knowledge.md](RESEARCH-case-knowledge.md).

> **Principle (Norman):** rules are universal, independent of person and scenario. Everything else is not
> universal: it differs from case to case, and it can change. There are at least two categories.

## 1. One conversation, sorted (pilot 09, 18804)

The persuadee declined. Here is what they said, and where each sentence goes.

| Words (turn) | v0.1 recorded it as | v0.2 category | Why |
|---|---|---|---|
| "Every year, St Jude / Humane Society / and Wounded Warriors" (12) | `contributes-regularly` | **habit** | a regular pattern; it continues without deliberation |
| "Oh yes, I have heard of Save the Children." (4) | evidence only | **event** | it happened (they heard of it), and cannot be undone |
| "my neighbor was bit by a tick last month and now has Lyme disease." (10) | evidence only | **event** (the bite) + **state** (has Lyme disease now) | one sentence, two parts: fixed and changeable |
| "we have a lot of people in need right here in the United States though." (6) | `requires person domestic` (hypothesis) | **preference** | ranks where help should go; it could change |
| "Or it could take away from the ones I currently sponsor." (16) | `committed-elsewhere` | **state** | the money is currently committed; an event could end that |
| "I don't think that person cares what country they are from" (8) | `rejects` a claim | **belief** | a view of how the world is; it could change |
| "St Jude is for the kids as well." (18) | `says-covered` | **belief** | a view that the need is already served |
| "I think I would like to continue donating to the three charities of my choice." (14) | statement of choice | **statement: choice** | a committed answer to the ask; constrains the chains |
| "I'm going to help Americans, my people." (20) | statement of choice | **statement: choice** (the latest, so binding) | |

The chains v0.1 found for this person still hold. What changes is that each fact now says **what kind** of thing it
is. That tells us what may change it, what a what-if may alter, and what a rule may read.

## 2. The two top categories

| | **Universal** | **Case** (not universal, changeable) |
|---|---|---|
| what | rules: condition → action | everything about this decision, this person and this scenario |
| where | the shared library | the program |
| who writes it | library maintenance, from many decisions | extraction, from one source |
| changes | only by a new library version | differs per case; within a case, most of it can change |
| precedents | production rules (ACT-R, Soar); Toulmin's warrant; event-calculus axioms; semantic memory | working memory; Toulmin's data; the event narrative and fluents; episodic memory |

The **scenario** (the task's options and world facts, such as "the task payment is part of the person's money") is
on the case side: it is not universal, although every person in one scenario shares it.

## 3. Case knowledge: categories

Each person predicate in the library declares its category. Extraction then records every fact in its category,
and the checks enforce the category.

| Category | Definition | Test for a sentence | Changes? | Rules read it? | Constrains chains? |
|---|---|---|---|---|---|
| **event** (a fact) | something that happened | can it be dated in the past, and would a later sentence only add to it, never undo it? "I paid last month", "I stopped giving" (the stopping) | **never** | yes | yes, as ground truth: no what-if or hypothesis may deny it |
| **state** | a condition that holds now | does "…still?" make sense, and could an event end it? "I'm short on cash this month" | yes | yes | no |
| **belief** | what the person takes to be true | could it be right or wrong about the world? "St Jude is for the kids as well", "most of it goes to overhead" | yes | yes | no |
| **preference** | a ranking of options or features | can it be rephrased "I'd rather X than Y"? "I prefer money order", "I don't want to donate" (as a leaning), "help people here first" | yes | yes | no |
| **habit** | a regular pattern of the person's own acts | a frequency word, or "I stopped / started X-ing"? "I seldom give", "every year I give to St Jude" | slowly | yes | no |
| **bias** | a systematic tendency in how the person evaluates, whatever the options are | would it apply to an unrelated choice? Anchoring on the first amount named; keeping things as they are | slowly | yes | no; usually a hypothesis, inferred from how the person talks |
| **statement** | what the person commits to or declares about this decision: the **choice** ("No, thank you", "I'll give $1") and **approval** ("they do great work", "yes, go ahead") | is it said as the person's own answer or stance on this decision? | it can be replaced by a later statement | **no** | **yes** |

"I stopped giving" is two facts: an **event** (the stopping) and a **habit** (not giving now). "I seldom give" is a
**habit**. Neither needs a rule-level "reason against". They are case facts that a rule may read.

## 4. Statements constrain

A **choice** statement constrains which option a chain may end in. That is already in v0.1: the latest statement
binds, and a contradicting chain fails.

An **approval** statement constrains **what a chain may rest on** (Norman: "Approval is a statement, a
constraint"). A chain fails if it uses a fact that contradicts the approval. For example, with "they do great
work" stated, a chain resting on `(doubts-effect person donate-a-little)` contradicts the person's own words, so it
fails.

The contradiction is universal knowledge, so it lives in the library:
`(conflicts (approves person ?x) (doubts-effect person ?x))`. The runtime rejects any chain that uses a fact, or a
conclusion, conflicting with a statement. Extraction writes approvals as statements, never as facts, so no rule reads
them. This mirrors the choice statement.

## 5. What changes

**Library (general-v8, for functional-v0.2):**
- every person predicate declares its category, and `check_library.py` requires one;
- approval moves out of the predicates and into statements, and `conflicts` declarations are added;
- the v7 predicates are each assigned a category (§6).

**Runtime:**
- statements of two kinds, `choice` and `approval`;
- a chain using a conflicting fact fails with the reason given;
- an event can never be a hypothesis, because it happened;
- distinct paths, already done (test 24).

**Extraction (skills and phase 2):** every fact carries its category, and the test for each category is in the
instructions.

**Unchanged:** rules are universal, extraction never writes one, statements are never facts, and outcomes are
never read.

## 6. The v7 predicates, by category

| Category | Predicates |
|---|---|
| event | `has-given-to`, `gave-example`, `asks-for`, `asks-for-some`, `offers-to-match`, `takes`, `asks-about`, `leaves-undecided`, `names-amount` |
| state | `needed-for`, `spare-only`, `none-to-spare`, `committed-elsewhere`, `means-limited`, `same-situation`, `rapport-with` |
| belief | `believes-effective`, `doubts-effect`, `small-is-enough`, `says-covered`, `takes-task-as` |
| preference | `values`, `interested-in`, `considers`, `requires`, `puts-first`, `keeps`, `pays-by`, `moves-action-later` |
| habit | `contributes-regularly`, `seldom-gives`, `holds-choice` |
| attitude-like, to be decided | `moved-by-need`, `feels-duty`, `worries-too-little`, `rejects`. These are feelings or stances; they are preferences or beliefs unless Norman wants a separate category |
| **statement** (moves out of the predicates) | `approves` |

## 7. Open for Norman

1. Is **attitude/feeling** (moved by the need, a felt duty) its own category, or a kind of preference?
2. **"I don't want to donate"**: the research splits it into a choice statement when it answers the ask, and a
   preference when it is a general leaning. Is that the line?
3. **The scenario** (options and world facts): should it be a third top category beside universal and case, as
   shared by all persons in a scenario?

## 8. Built so far (2026-09-29)

Runtime `lib/representation/functional-v0.2` and library `general-v8`. 29 conformance tests pass.

| Change | Test |
|---|---|
| distinct paths: reorderings are collapsed, one path per option, kind, set of person facts and assumptions | 24 |
| categories on person predicates; an **event** cannot be a plain hypothesis | 25 |
| **statement** predicates: never read by rules, never facts | 26 |
| **approval** statements constrain: a path using a conflicting fact fails | 27 |
| an uncertain **reading** of an event: `(alternative (PRED ...))`, one reading or the other, never neither | 28 |
| conflicts may depend on world facts: approving a goal conflicts with doubting an option that serves it | 29 |

**Round 3's 40 records, converted mechanically and run on v0.2 / general-v8.** The conversion moves `approves` facts
to approval statements. Six events that v0.1 had marked as hypotheses are kept as having happened, because their
uncertainty was about the reading, and the old records have no alternative to supply.

| | v0.1 / general-v7 | v0.2 / general-v8 |
|---|---|---|
| derivations → distinct paths | 242 listed | 242 → **169 paths** |
| statements explained | 29/31 | 29/31 |
| explained without an uncertain reading | 24/29 | **25/29** |
| paths failing an approval | — | 3, all in 9246 |

**9246 shows the constraint working, and a category error.** The paths to give nothing rest on doubting the
options, and they conflict with the recorded approval. But the approval's words were "the places I do donate are
often revolved around helping children". That is a habit or preference about the person's own giving, not approval
of this recipient. Extraction under v0.2 must write an approval only for a judgment of **this** option or
recipient ("they do great work", "yes, go ahead").

## 9. Norman's answers (2026-09-29), and what they changed

1. **"Feelings are preferences."** `moved-by-need`, `feels-duty`, `worries-too-little` and `rejects` are
   preferences in general-v8.
2. **"'I don't want to donate' — always preferences. A statement will be hard rules, a preference is relatively
   flexible."** Only a committed declaration (the choice) or an approval is a statement. Wants are preferences.
3. **"'Universal' in a sense, not unique to one person or one time. It's ok to have a global 'universal', domain
   'universal', or scenario 'universal'."** Libraries are layered with `(extends ...)`:
   - `general-v8`, global: the rules;
   - `giving-v1`, domain: kinds of giving;
   - `pfg-donation-v1`, scenario: this task's options and world facts, which programs no longer repeat.

   `examples/1154-v02.dsl` uses the scenario layer and holds only the person's facts and the statement. It reaches
   give nothing by two distinct paths (essentials; already covered).

## 10. First pilot on v0.2 (functional-v0.2-pilot-01, 2026-09-29; no outcome read)

20 conversations nobody had read, on the layered libraries.

| | on general-v8 (as run) | same records on general-v9 |
|---|---|---|
| records passing every check | 19/20 (19595: an evidence type neither found nor unknown) | 19/20 |
| statements explained | 14/16 = 88% | **15/16 = 94%** |
| explained without an uncertain reading | 12/14 = 86% | **13/15 = 87%** |
| derivations → distinct paths | 132 → 116 | 132 → 116 |
| paths failing an approval | 1 (10991) | 0 |
| facts by category | 52 event · 36 preference · 16 belief · 12 habit · 6 state | |
| approval statements / alternative readings / hypotheses | 16 / 5 / 20 | |

**What the pilot corrected:**
- **Conflicts were too broad** (10991: "I dont trust non profits" said by someone who approved of the cause).
  Approving a cause while distrusting the organisations that serve it is consistent. In general-v9, conflicts hold
  only between an approval and doubt or rejection of the **same** thing.
- **Distrust of a kind of recipient** is a belief `distrusts`, with the rule `distrusted-recipients` (general-v9). The
  gap had now recurred in 4 conversations: 14810, 15041, 8960, 10991.
- **A requirement the person considers met** (11095, 11791) was written as `requires`, which rules every gift out. It
  is a belief (`believes-effective`), not a requirement. This goes into the extraction guidance.

**Still unexplained:** 17486, "I'll donate the 30 cents I get with this HIT". The person believes the whole payment
is 30 cents. No predicate states what the person believes a resource is.

Layers for v9: `general-v9` (global), `giving-v2` (domain), `pfg-donation-v2` (scenario).

## 11. Second pilot on v0.2 (functional-v0.2-pilot-02, 2026-09-29; no outcome read)

20 new conversations on `pfg-donation-v2` → `giving-v2` → `general-v9`, with pilot 01's two corrections in phase 2.

| | pilot 01 (records re-run on v9) | **pilot 02 (v9)** |
|---|---|---|
| records passing every check | 19/20 | **16/20** |
| statements explained | 15/16 = 94% | **18/19 = 95%** |
| explained without an uncertain reading | 13/15 = 87% | **17/18 = 94%** |
| derivations → distinct paths | 132 → 116 | 131 → 111 |
| paths failing an approval | 0 | 0 |

Both explanation bars are met on two consecutive fresh pilots. The check bar is not:
- **An event that no function covers.** Three failures are the persuader's request, recorded with no function.
  Phase 2 may neither leave an event unrecorded nor add a function. The instructions must say which gives way.
  Two options: phase 1 always records the request as a function (`task` evidence), or a fact about the setting may
  cite evidence without a function. Removing those facts leaves every explanation standing.
- One phase-1 omission (14596: an evidence type neither found nor unknown).

The one unexplained case, 11953, is a rule gap: pay taken as earnings, and suspicion of the asker, toward giving
nothing. See the pilot README.
