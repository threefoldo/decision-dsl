---
name: decision-computational-interpretation
description: >-
  Steps 4–5 of the decision pipeline (functional-v0.1): state one person's situation as facts and preferences in
  the shared library's predicates, each quoting the source; mark readings the words leave open as hypotheses; record
  statements of the choice (committed declarations only); record a gap where the library cannot state or carry a
  function; then assemble the program. Never writes a rule. Works for any decision and any source. Use after the
  functional specification, or when asked to "translate to DSL", "write the facts", or "write the program".
---

# Facts, preferences, statements and gaps (pipeline steps 4–5)

Part of `decision-pipeline`. Inputs: the record's `evidence` and `functions`, and the shared library
(`lib/representation/functional-v0.1/library/`). Output: the record's case knowledge by kind (`events`, `states`, `beliefs`, `preferences`, `habits`, `biases`), its `statements` (`choice`, `approval`) and `gaps`, and the program.

## Categories (functional-v0.2)

The **universal** side is not written by extraction. It is layered: global rules, then domain knowledge, then the
scenario (its options and world facts). None of it is unique to one person or one time. Everything extraction
writes is **case** knowledge, and each person fact belongs to the category its predicate declares:

| Category | What it is | Test | Example |
|---|---|---|---|
| **event** | something that happened; it cannot change | could it be dated in the past, and would a later sentence only add to it? | "I paid last month", "I stopped giving" (the stopping) |
| **state** | holds now, and can change | does "…still?" make sense? | "I'm short on cash this month" |
| **belief** | what the person takes to be true | could it be right or wrong about the world? | "most of it goes to overhead" |
| **preference** | ranks options or features; flexible. **Feelings and wants are preferences** | can it be read as "I'd rather…", or as a want or a feeling? | "I prefer money order", "I don't want to donate", "that is so sad" |
| **habit** | a regular pattern of one's own acts | a frequency word, or "stopped/started X-ing"? | "I seldom give" |
| **bias** | a systematic tendency in how the person evaluates | would it apply to an unrelated choice? usually a hypothesis | anchoring on the first amount named |

**Statements are hard constraints, not facts.** A statement is a **committed declaration** that the chains must
satisfy:
- the **choice** ("I'll give $1", "No, thank you");
- **approval** of this option or recipient ("they do great work", "yes, go ahead").

A want ("I don't want to donate") is always a **preference**: flexible, a fact rules may read, never a constraint.
An approval is written only for a judgment of *this* option or recipient. Approving a cause does not conflict with
distrusting the organisations that serve it; distrust of a kind of recipient is a belief. A requirement the person
considers **met** ("most of the money goes to the children, so fine") is a belief that the option works, not an
unmet requirement. A remark about the person's own giving
("the places I donate help children") is a habit or preference, not an approval.

**Events are fixed.** An event is never a plain hypothesis. If the *reading* of an event is uncertain (which option
the request named), give the other reading: `"alternative": "(asks-for persuader donate-all)"`. The search then runs
with one reading or the other, never neither.

## What step 4 may write

| Write | Never write |
|---|---|
| facts about the people, in the library's **person** predicates | a rule, a meaning, or an order of rules |
| preferences, such as `(values person GOAL)` or `(considers person OPTION)`, which are person facts too | a derived fact, such as `(ruled-out …)`: only rules conclude those |
| hypotheses: a fact that is one reading among several, with the other reading named | a statement of the choice as a fact |
| statements (`targets` for the choice, `statements` for approval): committed declarations only | a fact the words do not state, to make a chain work |
| gaps: what the library cannot state or carry | two sentences joined into one fact that the words do not join |

Rules are functional and shared. A rule written for one person would only restate what they did, and could never
be shared. So step 4 describes the situation in the library's terms, and the runtime's search decides what follows.

## Step 4: the situation as facts

Read the library's predicate declarations (`(predicate NAME ARITY person|world|derived (says "..."))`) and its
rules. For every function in the specification:

1. **Find the person predicates that state what the function takes in.** "Needing the savings for rent" →
   `(needed-for savings essentials)`. "Believes the organization uses help well" → `(believes-effective person
   volunteer-there)`.
2. **Write each fact** with the one evidence item whose exact words state it:
   `{"atom": "(needed-for savings essentials)", "function": "F2", "evidence": "E6", "hypothesis": null}`.
   - Use `person` for the decision-maker. Other people get plain names from their role (`seller`, `recruiter`,
     `friend`). A fact about someone else quotes that person's words.
   - Use the names the task gives for the options and resources. Use the library's constants where it has them.
3. **Each sentence stands on its own.** Write a fact about the decision's options only when the sentence itself is
   about this choice. A sentence about another occasion, another option set, or the means (how to pay, when to
   start, which form to fill in) is a fact about *that*, not about these options. Do not join two sentences into
   one fact unless the words join them. For example, "Can I start in March?" followed by "I'll drive my own car
   there" is two independent facts: when, and how to get there. Neither is a decision about the offer.
4. **Record facts and preferences whether or not a rule reads them.** Considering an option, worrying it is not
   enough, being interested, asking about something, and the means of payment are all facts about the person. Use
   the library's predicates for them. If the library has no predicate that can state one, record a `predicate` gap
   (below). It is a missing word, not a missing rule.
5. **Attach the fact to what the words attach it to.** Money needed "for my rent" belongs to the savings the rent
   comes from. It does not attach to the option's cost unless the words connect them. Check what the rules'
   conditions actually read.
6. **Write the end state.** Where the person changed their mind, write what holds at the end. A question that was
   answered is not an open question.
7. **Hypotheses.** Mark a fact as a hypothesis only when another reading is at least as plausible from the words
   **and** would change the fact: `"hypothesis": "the other reading"`. The plain meaning of a sentence is not a
   hypothesis. The search runs with and without each hypothesis (at most 6 per program).
8. **Cover what the words cover.** A refusal, deferral or limit applies to every option the words cover ("not right
   now" defers any option, not only the largest). Having nothing to spare is stated as nothing to spare, not as a
   need that would still leave some over.
9. **Every fact serves a function.** If step 3 missed something, record it in `notes`; do not write a fact with no
   function.
10. **Gaps.** Record a gap wherever the library falls short:
   - `{"function": "F3", "kind": "predicate", "note": "..."}` when no predicate can state what the words say. Say
     what a predicate would need to state.
   - `{"function": "F3", "kind": "rule", "note": "..."}` when the facts can be stated, the function favours an
     option, and no shared rule reads them toward it. Say what a general rule would need to conclude, in words that
     name no domain.

   Gaps are the input to library maintenance. Never fill one by writing a rule, or by bending a fact to fit an
   existing rule.

## Statements of the choice (`targets`)

A statement of the choice is a **committed declaration** of what the person does about this decision: "I'll take
the job", "No, thank you", "I'll give $10", "I'm buying the blue one". Record it as `{"option": "...", "evidence":
"E9"}`, with the option the declaration names. If the declaration commits to a kind of option without saying which
(for example "I'll give something" when the options differ only in amount), the task defines a group option that
covers them.

These are **not** statements. They are facts or preferences:
- a question about an option or amount ("Is $10 enough?" means considering $10, perhaps worried it is too little);
- interest ("I'd be interested in that");
- a condition ("I'll do it if you match it");
- the means ("I'll pay by card", "I'll mail a check").

A statement is never also written as a fact, because no rule may read it. It constrains the chains: a chain that
contradicts the latest statement fails (see `decision-trace-compare`).

## Step 5: the program

The program (functional-v0.5) has:
- the options and world facts, which usually come from the scenario library it `uses`;
- the case knowledge from step 4, **one section per kind**, each item written as its kind;
- the statements: each `choice` and `approval`, with its turn.

It contains no rules, no order and no steps. The runtime rejects an item written as the wrong kind, so an operation
can act on one kind: keep every event fixed, or change a preference.

```racket
(decision offer-17
  (uses job-offers-v1)
  (events
    (event (asks-for recruiter negotiate) (words "Would you like to discuss the salary?") (evidence E4) (turn 4)))
  (states
    (state (needed-for savings essentials) (words "I need that money for rent.") (evidence E6) (turn 6)))
  (beliefs
    (belief (believes-effective person accept) (words "They really invest in people there.") (evidence E3) (turn 3)
            (hypothesis "praise of the company in general, not a reason to join")))
  (statements
    (choice decline (words "I'm going to pass.") (evidence E11) (turn 14))))
```

When code assembles the program from the record, step 5 is mechanical.
