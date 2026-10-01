# functional-v0.5: the current implementation

Norman (2026-09-30): "Don't create a new version/sub-version every time to solve a problem; merge it to v0.5." "Any
progress should be reflected in notebooks, instead of creating a new version." v0.5 is changed in place from here on.
Each section below is one step, newest last. Progress is shown in a **new notebook** each time, and existing
notebooks are left as they were (Norman: "Don't update the existing notebooks, add a new one"):
- `01_current_implementation.ipynb`: case knowledge by kind; the compact conversation;
- `02_statements_and_reasons.ipynb`: events and because-links; the four kinds of statement; what explains each
  choice; a dated Progress table. The library files keep their names (`general-v11`, `giving-v4`, `pfg-donation-v4`) and are
updated in place.

## 2026-09-30 · case knowledge by kind, in the program and in the extraction

2026-09-30. Norman, on the v0.4 notebook:

> The display of conversations is not easy to read. The extraction still contains only category, "fact", that make
> further operations difficult.

### What changed

**Before (v0.4):** every item was a `fact`, and its kind was a label.

```racket
(facts
  (fact (moves-action-later person donate-a-little) (words "Maybe, not right now.") (evidence E12) (turn 10))
  (fact (has-given-to person helping-children-abroad) (words "I have that for monthly donation …") (evidence E8) (turn 8)))
(targets (target donate-a-little (words "okay lets do $1.") (evidence E14) (turn 12)))
```

**Now (v0.5):** one section per kind, and each item is written as its kind.

```racket
(events
  (event (has-given-to person helping-children-abroad) (words "I have that for monthly donation …") (evidence E8) (turn 8)))
(preferences
  (preference (moves-action-later person donate-a-little) (words "Maybe, not right now.") (evidence E12) (turn 10)))
(statements
  (choice donate-a-little (words "okay lets do $1.") (evidence E14) (turn 12)))
```

- The kinds are **events, states, beliefs, preferences, habits, biases**. The runtime rejects an item written as
  the wrong kind, and rejects the v0.4 `(facts …)` and `(targets …)`.
- **Statements** are `(choice …)` and `(approval …)`, together in `(statements …)`.
- **World facts** particular to one decision go in `(world …)`.
- **The extraction record** (agent `decision-case-knowledge`) has one list per kind, the same as the program:
  `events`, `states`, `beliefs`, `preferences`, `habits`, `biases`, plus
  `statements: {choice, approval}`. There is no single `facts` list with a category label.
- **The display** shows a conversation as a table with one row per turn: the persuader's words in one column, and
  the persuadee's in the other.

What the kinds are for: an operation can select or change one kind without reading labels. For example, it can keep
every event fixed and change a preference, or list what the person believes.

The rules, the libraries (`general-v11`, `giving-v4`, `pfg-donation-v4`) and the search are unchanged.

### Checks

- **Conformance:** 39 tests pass. They are v0.4's 38 in the new syntax, plus test 39: an item written as the wrong
  kind is rejected, and so is `(facts …)`.
- **The agents pilot's 20 records,** converted mechanically to the new format
  (`learning/notebooks/decision-dsl/functional-v0.5/build.py`). They give the **same chains in 20 of 20** as under
  v0.4.
- **Notebook:** `learning/notebooks/decision-dsl/functional-v0.5/01_current_implementation.ipynb`.

## 2026-09-30 · every event the words state, and the causes the person gives

2026-09-30. Norman, on 18704 in the v0.5 notebook: "At least one event missing in the program: 'cancelled the
monthly donation', 'because having a baby'."

### Where it was lost

Turn 8 of 18704: "I have that for monthly donation with them but I cancelled it at the moment since I just had a
baby and trying to save money for my baby."

| step | what it kept |
|---|---|
| evidence (step 2) | E8 and E9, with E9 described as "a monthly donation to this charity that was stopped" |
| functions (step 3) | F2 "past monthly donor", F3 "saving money for a new baby" |
| case knowledge (step 4) | `has-given-to` and `committed-elsewhere` only. The stopping and the baby became a **predicate gap**, because no predicate could state them |
| program | no stopped gift and no baby, and no link between them |

A gap never reaches the program, so the events were lost silently.

### What changed

- **Library `general-v11`:** adds the events `(stopped-giving person KIND)` and `(life-event person WHAT)`, for
  example `new-baby`, `income-loss` or `new-job`. No rule reads them yet: events are recorded whether or not a rule
  reads them. The domain and scenario layers are `giving-v4` and `pfg-donation-v4`.
- **Runtime:** any item may carry `(because ATOM …)`, the cause the person gives in their own words.
  Each cause must itself be an item of the program. The output lists every link under `reasons`, and each chain
  shows the links on its facts. No rule reads a link yet. 40 tests pass; the new one is test 40.
- **Extraction (agent `decision-case-knowledge`, CASE.md):**
  - record every event the words state;
  - record the causes the person gives;
  - use every evidence item, or set it aside with a reason. The build checks this.

18704 now reads:

```racket
(events
  (event (has-given-to person helping-children-abroad) (words "I have that for monthly donation …") (evidence E8) (turn 8))
  (event (stopped-giving person helping-children-abroad) (words "…") (evidence E8) (turn 8)
         (because (life-event person new-baby) (committed-elsewhere person money)))
  (event (life-event person new-baby) (words "…") (evidence E8) (turn 8)))
(states
  (state (committed-elsewhere person money) (words "…") (evidence E8) (turn 8) (because (life-event person new-baby))))
```

### Step 4 redone for all 20 (`learning/notebooks/decision-dsl/functional-v0.5/`)

- Three `decision-case-knowledge` agents re-extracted step 4. One item was sent back: in 4405, "I would like to donate
  as well" is a want, not a statement.
- **Checks:** every record passes, and no evidence item is left unused or without a reason.
- **Counts:** 99 events (95 before) and 5 because-links.
- **New events:**
  - 18704: the gift stopped, and the new baby;
  - 14830: a loss of income, given as the cause of needing the pay for essentials;
  - 18083: a new job.
- Set-aside evidence is mostly the task setting, persuader turns whose answer is recorded elsewhere, and repeated
  words.

Notebook: `learning/notebooks/decision-dsl/functional-v0.5/02_statements_and_reasons.ipynb`. Its §6 lists the six
changes that wait for Norman, each with the person's words, what the program does now, and the question.

## 2026-09-30 · the seven kinds, statement first

2026-09-30. From Norman's answers to the six proposed library changes (the notebook's last section):

> 1, both are statements, not rules; the matched rule should be "donate-a-little"; 2, suspection is also a kind of
> statement, that's the reason not to donate, not rules; 3-5 are also statements, not rules; 6, "feel good" is a
> state, "donate 40" is a statement. The definition for all categories, especially for statement, should be
> updated, and the extraction skill needs to be updated as well.

He then settled three boundaries:
- A view said about this decision is a **statement**. "Belief" is only for views of the world in general.
- **All feelings are states.** This replaces "feelings are preferences" from 2026-09-29.
- **Wants stay preferences**, even "I don't want to donate" said in answer to the ask.

### The seven kinds

Ask first whether a sentence is a statement: is the speaker declaring their position on this decision, or saying
why?

| kind | what it is | from the pilots |
|---|---|---|
| **statement** | a participant's own declaration about this decision | see below |
| event | something that happened; it cannot change | "I cancelled it", "I just had a baby", the persuader's request |
| state | how the person is now, including every feeling | "I feel good about this", "that is so sad", "I'm short on cash" |
| belief | a view of the world in general, not tied to this decision | "charities spend a lot on salaries" (said in general) |
| preference | a ranking or a want | "I'd rather donate locally", "I don't want to donate" |
| habit | a regular pattern of one's own acts | "every year I give to St Jude" |
| bias | a systematic tendency in evaluating | anchoring on the first amount named |

### Statements, and what each does

| statement | what it does | from the pilots |
|---|---|---|
| **choice** (anyone's) | the decision-maker's choice binds the chains. Another participant's choice is recorded as theirs. The option is matched from the declared amount | 15308: persuader "I think I will donate .40" → the persuader's `donate-a-little`; persuadee "I like to donate 0.40" → `donate-a-little` |
| **reason** | linked to the choice it explains; the person's own explanation, with no rule to derive it | 11953: "Maybe you are getting something if I donate, but no" → reason for `give-nothing`; 14596: "earning less than 2 dollars for that time would be a waste" |
| **judgment** of the recipient or gift | constrains what a chain may rest on (as approval did) | 18083: "I don't know if it would actually go to a foundation"; "they do great work" |
| **claim** | recorded as said, with who said it | 16955: "I donate to children charity right here in the United States already"; 14830: persuader "The payment for this HIT is 30 cents" |

How this changes the six proposed rules (the notebook's last section, before this change):
- **1–5 need no new rule.** What the people said is recorded as their statements.
- **4814 is no longer unexplained for want of a rule.** "I feel good about this" is a state, and "20 cents for now
  agreed" is the choice.

### What follows (not built yet)

- **Runtime:** statements of four kinds, `choice` (with `by`), `reason` (with `for`), `judgment` and `claim`, in
  place of `choice` / `approval`.
- **Library:** the feeling predicates move to state: `moved-by-need`, `feels-duty`, `worries-too-little`.
- **Extraction:** redo step 4 for the 20 people under these definitions, and rebuild the notebook.

Updated now:
- the skill `decision-computational-interpretation`, sections Categories and Statements, and its gap rule;
- the agent `decision-case-knowledge`.

### Built (2026-09-30)

- **Runtime `lib/representation/functional-v0.5`:** statements of four kinds:
  - `(choice OPTION (by WHO))`: only the person's choices bind the chains;
  - `(reason (for E) (says …))`: listed as `stated_reasons` for the binding choice;
  - `(judgment (approves|doubts …))`: constrains which facts a chain may rest on;
  - `(claim (says …) (by WHO))`.

  The earlier `(approval …)` is rejected. 43 tests pass.
- **Library `general-v11`:** `moved-by-need`, `feels-duty` and `worries-too-little` are states, and `doubts` is a
  judgment. The domain and scenario layers are `giving-v4` and `pfg-donation-v4`.
- **Step 4 redone for the 20 people** (`learning/notebooks/decision-dsl/functional-v0.5/`).
  - Three agents, with seven revisions sent back. The manager's decisions are in `decisions.jsonl`. One of them:
    when a stated reason reports a condition of the person ("im in need myself"), the condition is also recorded as
    a state, because it is how the person is.
  - Every record passes, and every evidence item is used or set aside.
  - What explains each choice (`data/explained.json`):

    | explained by | people |
    |---|---|
    | the person's own stated reason | 5 |
    | a chain | 6 |
    | both | 5 |
    | only a chain resting on a hypothesis | 1 |
    | neither | 2 (4814, 18083) |
    | no choice stated | 1 |

- **Notebook:** `learning/notebooks/decision-dsl/functional-v0.5/01_current_implementation.ipynb`. §6 lists what is
  left:
  - a predicate for feelings;
  - 18083;
  - how to record a withdrawn judgment;
  - an alternative reading of a different kind.

## 2026-09-30 · everything in the program is usable by the search

Norman: "Anything in the program should contribute to the reasoning/searching. May not be used by all chains, but
should be useful to some rules. In other words, anything contribute to reasoning/searching should be extracted,
anything in the program should be usable by chains."

This replaces "record facts whether or not a rule reads them". Every item must be readable by some rule, or used by a
constraint:
- a choice binds the chains;
- a judgment or claim rules out chains that contradict it;
- a reason is a point a chain must pass through.

Words nothing can use stay in the evidence with a gap. The build now lists, for each program, the items nothing can
use. `reason` and `claim` as free text (added earlier the same day) fail this rule.


## 2026-09-30 · the strongest chains

Norman: "The human decisions and expressions are not accurate, usually contain redundant, even contradicting
information. that's part of the reasoning/searching -- find the strongest chains."

- **Reasons and claims are items**, written in person predicates the rules read:
  `(reason (for E) (needed-for task-pay essentials) …)`, `(claim (contributes-regularly person helping-children) …)`.
  The runtime adds them to the case knowledge. A chain through a reason the person stated for the binding choice is
  "through the stated reason".
- **Redundant and contradicting items are kept**, each at its own turn: a doubt and its withdrawal, a repeated need.
  An item said at several turns counts from the earliest, and each repetition is corroboration.
- **Strength**, compared in order with no weights, among chains that agree with the statements:
  1. through a stated reason;
  2. clean: no event after the choice, and not the choice's own words;
  3. fewer open readings;
  4. more evidence items stating its facts.

  The runtime marks the strongest chains, and answers with their option (`answer-with strongest-chain`, the default).
- **Library, changed in place:** three rules read items that extraction wrote but that no rule read:
  - `not-what-comes-second` (puts-first);
  - `not-what-they-stopped` (stopped-giving);
  - `not-for-one-who-gains`, with the new belief `suspects-gain`.
- **Tests:** 45 pass (42–45 are new or rewritten).
- **Extraction:** step 4 redone for the 20 people (`data/case-new`, runs in `data/run-03`). Items that nothing can use
  went from 167 to 0. Notebook: `learning/notebooks/decision-dsl/functional-v0.5/03_strongest_chains.ipynb`.

## 2026-09-30 · the rule checklist (quality and MECE)

Norman: "create a checklist for rules in the library, make sure the overall quality is good, and follow the MECE
principle, not too many overlap, and no gap." The checklist is in the skill `decision-library-update` (section "The
rule checklist"):
- A: each rule is sound on its own;
- B: mutually exclusive;
- C: collectively exhaustive;
- D: behaviour.

`check_library.py` reports the automatable items.

**First run, general-v11 against the 20 decisions of notebook 03:**

| item | finding |
|---|---|
| B7 overlap | `serve-a-wanted-goal-by-what-works`, `double-a-wanted-gift` and `join-others-in-a-wanted-goal` are each subsumed by `serve-a-wanted-goal`: whenever one fires, the broader one fires too, with the same choice |
| B9 renames | 13 single-condition rules. Most are the single entry from a kind into a shared conclusion (`needed-for` → `not-free`). Two only move between derived predicates (`withheld-is-not-free`, `not-what-one-cannot-pay`), and two merge into `gave-before` |
| C11 unread predicates | 12: `asks-about`, `considers`, `holds-choice`, `leaves-undecided`, `life-event` (read only as a cause), `names-amount`, `pays-by`, `rapport-with`, `rejects`, `seldom-gives`, `takes-task-as`, `worries-too-little` |
| C13 kinds | no predicate or rule for **bias** |
| C15 counterparts | `seldom-gives` (habit) has no rule, though `contributes-regularly` does; `worries-too-little` (a feeling) has no rule, though `small-is-enough` does |
| D17 never fired | `only-the-spare-part`, `wants-what-they-feel-bound-to`, `not-from-whom-they-distrust`, `not-more-than-enough`, `what-comes-first`, `a-peer-choice`, `do-as-a-peer-does` |

The fixes wait for Norman's review.

