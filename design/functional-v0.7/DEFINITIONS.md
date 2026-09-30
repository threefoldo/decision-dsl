# functional-v0.7: the seven kinds of case knowledge, with statement first

2026-09-30. From Norman's answers to the six proposed library changes (functional-v0.6 notebook §6):

> 1, both are statements, not rules; the matched rule should be "donate-a-little"; 2, suspection is also a kind of
> statement, that's the reason not to donate, not rules; 3-5 are also statements, not rules; 6, "feel good" is a
> state, "donate 40" is a statement. The definition for all categories, especially for statement, should be
> updated, and the extraction skill needs to be updated as well.

He then settled three boundaries:
- A view said about this decision is a **statement**. "Belief" is only for views of the world in general.
- **All feelings are states.** This replaces "feelings are preferences" from 2026-09-29.
- **Wants stay preferences**, even "I don't want to donate" said in answer to the ask.

## The seven kinds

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

## Statements, and what each does

| statement | what it does | from the pilots |
|---|---|---|
| **choice** (anyone's) | the decision-maker's choice binds the chains. Another participant's choice is recorded as theirs. The option is matched from the declared amount | 15308: persuader "I think I will donate .40" → the persuader's `donate-a-little`; persuadee "I like to donate 0.40" → `donate-a-little` |
| **reason** | linked to the choice it explains; the person's own explanation, with no rule to derive it | 11953: "Maybe you are getting something if I donate, but no" → reason for `give-nothing`; 14596: "earning less than 2 dollars for that time would be a waste" |
| **judgment** of the recipient or gift | constrains what a chain may rest on (as approval did) | 18083: "I don't know if it would actually go to a foundation"; "they do great work" |
| **claim** | recorded as said, with who said it | 16955: "I donate to children charity right here in the United States already"; 14830: persuader "The payment for this HIT is 30 cents" |

How this changes the six items from v0.6 §6:
- **1–5 need no new rule.** What the people said is recorded as their statements.
- **4814 is no longer unexplained for want of a rule.** "I feel good about this" is a state, and "20 cents for now
  agreed" is the choice.

## What follows (not built yet)

- **Runtime:** statements of four kinds, `choice` (with `by`), `reason` (with `for`), `judgment` and `claim`, in
  place of `choice` / `approval`.
- **Library:** the feeling predicates move to state: `moved-by-need`, `feels-duty`, `worries-too-little`.
- **Extraction:** redo step 4 for the 20 people under these definitions, and rebuild the notebook.

Updated now:
- the skill `decision-computational-interpretation`, sections Categories and Statements, and its gap rule;
- the agent `decision-case-knowledge`.

## Built (2026-09-30)

- **Runtime `lib/representation/functional-v0.7`:** statements of four kinds:
  - `(choice OPTION (by WHO))`: only the person's choices bind the chains;
  - `(reason (for E) (says …))`: listed as `stated_reasons` for the binding choice;
  - `(judgment (approves|doubts …))`: constrains which facts a chain may rest on;
  - `(claim (says …) (by WHO))`.

  The v0.6 `(approval …)` is rejected. 43 tests pass.
- **Library `general-v13`:** `moved-by-need`, `feels-duty` and `worries-too-little` are states, and `doubts` is a
  judgment. The domain and scenario layers are `giving-v6` and `pfg-donation-v6`.
- **Step 4 redone for the 20 people** (`learning/notebooks/decision-dsl/functional-v0.7-case-rerun/`).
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

- **Notebook:** `learning/notebooks/decision-dsl/functional-v0.7/01_current_implementation.ipynb`. §6 lists what is
  left:
  - a predicate for feelings;
  - 18083;
  - how to record a withdrawn judgment;
  - an alternative reading of a different kind.
