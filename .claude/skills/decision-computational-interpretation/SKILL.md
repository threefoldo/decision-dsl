---
name: decision-computational-interpretation
description: >-
  Steps 4–5 of the historical seven-step decision pipeline: state one person's situation as case knowledge of seven kinds (statement,
  event, state, belief, preference, habit, bias), each quoting the source; statements are the participants' own
  declarations about the decision (the choice, judgments, stated reasons, claims); mark readings the words leave open
  as hypotheses; record gaps and assemble a fixed-library program. Use after a legacy functional specification
  or for a selected historical pilot; new staged extraction uses decision-observation-stage and rule search uses decision-rule-stage.
metadata:
  version: "1.1"
---

# Facts, preferences, statements and gaps (pipeline steps 4–5)

For new discovery follow [decision-observation-stage](../decision-observation-stage/SKILL.md)
and [decision-rule-stage](../decision-rule-stage/SKILL.md). The legacy usable-only categories,
library paths, and choice-linked timing below belong to their original pilot contracts.
New observation extraction preserves relevant unused evidence, actual utterance time, separate
event time, unknowns, and targets independently of later inference needs.

Part of `decision-pipeline`. Inputs: the record's `evidence` and `functions`, and the shared library
(`lib/representation/functional-v0.1/library/`). Output: the record's case knowledge by kind (`events`, `states`, `beliefs`, `preferences`, `habits`, `biases`), its `statements` (`choice`, `approval`) and `gaps`, and the program.

## Categories (Norman, 2026-09-30)

The **universal** side is not written by extraction. It is layered: global rules, then domain knowledge, then the
scenario (its options and world facts). None of it is unique to one person or one time. Everything extraction
writes is **case** knowledge. There are seven kinds.

**Statement comes first.** Before placing a sentence anywhere else, ask: is it a participant's own declaration
about **this** decision, meaning what they will do, how they judge the recipient or the gift, or why? If it is, it
is a statement.

| Kind | What it is | Test | Examples (from the pilots) |
|---|---|---|---|
| **statement** | a participant's own declaration about this decision: the choice, a judgment of the recipient or gift, a reason given for the choice, a claim the decision rests on | is the speaker declaring their position on this decision, or why? | "I like to donate 0.40" (choice); persuader "I think I will donate .40" (the persuader's choice); "Maybe you are getting something if I donate, but no" (reason); "I don't know if it would actually go to a foundation" (judgment); "earning less than 2 dollars for that time would be a waste" (reason); "I donate to children charity right here in the United States already" (claim); "St Jude is for the kids as well", said while refusing (a view said about this decision) |
| **event** | something that happened; it cannot change | could it be dated in the past, and would a later sentence only add to it? | "I cancelled it", "I just had a baby", the persuader's request |
| **state** | how the person is now, and can change. **All feelings are states** | does "…still?" make sense, or is it a feeling? | "I feel good about this", "that is so sad", "it makes me so happy", "I'm short on cash this month" |
| **belief** | what the person takes to be true about the world **in general**, not tied to this decision | could it be right or wrong about the world, and is it said without reference to this gift or recipient? | "charities spend a lot on salaries" (said in general) |
| **preference** | ranks options or features, or a want; flexible. **Wants are always preferences**, even in answer to the ask | "I'd rather…", or a want? | "I prefer money order", "I'd rather donate locally", "I don't want to donate" |
| **habit** | a regular pattern of one's own acts | a frequency word? | "every year I give to St Jude", "I seldom give" |
| **bias** | a systematic tendency in how the person evaluates | would it apply to an unrelated choice? usually a hypothesis | anchoring on the first amount named |

**What a statement does.** A statement is taken as said. No rule derives it, and no rule reads it.
- **The choice** constrains the chains: a chain to another option fails. Its option is matched from what was
  declared by the scenario's options. For example, "0.40" of a $2 payment is `donate-a-little`.
- **A reason** is linked to the choice it gives a reason for (`because`). A choice with a stated reason is explained
  in the person's own words. No rule is added to derive it. A reason said in a later turn that answers the choice
  counts from the choice (a chain through it is not "after the choice").
- **A judgment** of the recipient or gift ("they do great work", "I don't know if it would actually go to a
  foundation") constrains which facts a chain may rest on, as approval did.
- **A claim** the decision rests on is recorded as said, with who said it.
- Another participant's statements (the persuader's own amount, the persuader's claim that "the payment for this HIT
  is 30 cents") are statements of that participant.

Do **not** propose a new rule for something the person stated. A stated reason is the explanation.

**Events are fixed.** An event is never a plain hypothesis. If the *reading* of an event is uncertain (which option
the request named), give the other reading: `"alternative": "(asks-for persuader donate-all)"`. The search then runs
with one reading or the other, never neither.

## What step 4 may write

| Write | Never write |
|---|---|
| facts about the people, in the library's **person** predicates | a rule, a meaning, or an order of rules |
| preferences, such as `(values person GOAL)` or `(considers person OPTION)`, which are person facts too | a derived fact, such as `(ruled-out …)`: only rules conclude those |
| hypotheses: a fact that is one reading among several, with the other reading named | a statement of the choice as a fact |
| statements: the participants' own declarations about this decision (choice, judgment, reason, claim) | a fact the words do not state, to make a chain work |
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
4. **Write only what the search can use; extract everything it can use** (Norman, 2026-09-30). An item goes in the
   program only if some rule reads its predicate or a constraint uses it (choice, judgment, claim, reason). Anything in
   the words that a rule or constraint can use is extracted, even if no chain uses it in this case. Words that bear on
   the decision but that nothing can use are set aside with a gap (missing predicate or rule), never written as an
   item that no rule reads. This replaces "record facts whether or not a rule reads them".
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
   existing rule. **A stated reason is not a rule gap:** when the person says why ("Maybe you are getting something if
   I donate, but no"), record it as a statement linked to the choice, and do not ask for a rule.

## Statements

A statement is a participant's own declaration about this decision. Record each as said, citing its evidence:

```json
"statements": {
  "choice":   [{"option": "donate-a-little", "evidence": "E12", "by": "person"},
               {"option": "donate-a-little", "evidence": "E11", "by": "persuader"}],
  "judgment": [{"atom": "(doubts-effect person helping-children-abroad)", "evidence": "E8"}],
  "reason":   [{"evidence": "E20", "for": "E20", "says": "suspects the asker gains from the gift"}],
  "claim":    [{"evidence": "E8", "says": "already gives to children's charity in the United States"}]
}
```

- **choice:** a committed declaration of what the speaker does: "I'll give $1", "No, thank you", "I like to donate
  0.40". Match the option from what was declared, using the scenario's options.
  **A hedged declaration is a consideration, not a choice** (Norman, 2026-10-02): "maybe I'll donate $.50", "How
  about .50. Will that be ok?", "Can I donate $.30?", "I am thinking I may donate a little", "I might donate
  something down the road" are `(considers person OPTION)` (a preference) or a deferral. A commitment with a
  check-question ("20 cents for now agreed, o.k.?", "So each of us will donate $1?") is a choice, and so is a firm
  gift whose amount is hedged ("Yes I will make a donation, however it might be small" is `donate`).
- **judgment:** of this recipient or gift: approval ("they do great work") or doubt ("I don't know if it would actually
  go to a foundation").
- **reason:** a ground the speaker gives for a choice. `for` names the choice's evidence. The reason may share the
  choice's sentence ("Maybe you are getting something if I donate, but no"), or **come in a later turn that answers
  the choice** (Norman, 2026-10-02: "count the reasons that answer the refusal"): "No. Not at this time." (turn 6), then,
  challenged, "The struggle is real" (turn 8) is a reason `for` the turn-6 choice. It counts from the choice it
  answers, not as something said after it. Small talk, questions and new topics after a choice are not reasons.
- **claim:** a statement of fact the speaker makes that the decision rests on ("I donate to children charity right
  here in the United States already"; the persuader's "The payment for this HIT is 30 cents").

These are **not** statements. They are other kinds:
- a question about an option or amount ("Is $10 enough?": considering $10, perhaps worried it is too little);
- interest or a want ("I'd be interested in that", "I would like to donate as well"): preference;
- a feeling ("I feel good about this"): state;
- the means ("I'll pay by card"): preference.

A statement is never also written as another kind. A chain that contradicts the binding choice (the latest) fails;
a chain resting on a fact that contradicts a judgment fails.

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
