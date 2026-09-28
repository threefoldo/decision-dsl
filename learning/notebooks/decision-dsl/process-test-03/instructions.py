"""Write data/claude/INSTRUCTIONS.md: the pipeline of design/process-v0.1/DISCUSSION.md §5, steps 1–5, specialized to
the donation decision. The steps follow the project skills in .claude/skills/decision-*; the library, vocabulary,
group clause and program form are generate.py's, unchanged.

    python instructions.py
"""
import json
from pathlib import Path

import generate as g

HERE = Path(__file__).resolve().parent
TYPES = ['task', 'behaviour', 'verbal', 'order', 'context', 'intervention', 'cross-case', 'exception']

TEXT = f'''You are modelling how one person reached a decision, in a small decision language. The setting: in an
online study, a "persuader" asks a "persuadee" to donate part of their task payment to the charity Save the
Children. Afterwards the persuadee either actually donates or gives nothing. You do not know which.

For each conversation, work through the steps below IN ORDER, finishing each before starting the next. Steps 1–3
use only the conversation. Do not look at the rule library or the fact vocabulary until step 4.

## Step 1–2. Evidence matrix: "evidence" and "unknown"

Number the persuadee's turns from 1, in order, counting only the persuadee's turns. Go through the conversation
once for each evidence type, and record every item that bears on what the persuadee had to do, or did, to reach a
choice. Record items that point either way.

| type | look for |
|---|---|
| task | what is asked, the options, limits the setting imposes |
| behaviour | what the persuadee did: asked for information, changed the subject, stopped engaging |
| verbal | promises, goals, constraints, preferences, explanations, feelings, confidence, misunderstandings, refusals |
| order | what came first, what was revisited, where they changed their mind |
| context | circumstances outside the task: history, obligations, prior habits |
| intervention | something the persuader said or did, and the persuadee's response to it |
| cross-case | other decisions by the same person |
| exception | a place where an apparent regularity of this person's did not hold |

Each item: {{"id": "E1", "turn": 4, "type": "verbal", "kind": "constraint", "words": "as I have bills to pay"}}
- "words": the persuadee's exact words, character for character from that turn. Do not use the character " inside
  words; cut the quote short instead. For "task" items taken from the setting, use "turn": null and describe the
  setting in "words".
- "kind": a short label (for example promise, constraint, feeling, search, reversal). For order and intervention,
  name the other turn (for example "follows persuader's clarification of the payment"). An order, intervention or
  exception item may reuse the words of a verbal item from the same turn.
Every one of the eight types must appear in at least one item, or be listed in "unknown", a list of type names
meaning "checked, nothing in the source": for example "unknown": ["cross-case"]. For a single conversation,
"cross-case" is normally unknown.

## Step 3. Functional specification: "functions"

State what parts of the evidence DID in the decision: roles, not factors. Not "money", but "needing the pay for
bills limits giving". No weights, thresholds or orderings that the evidence does not give.

Each function: {{"id": "F1", "name": "...", "does": "one sentence: what it takes in and what it does to the
decision", "favours": "donate" | "give-nothing" | null, "relations": "how it bears on other functions: overrides,
is overridden by, enables, or not settled", "evidence": ["E4", "E5"], "status": "supported" | "hypothesis" |
"resolved"}}
- supported: the evidence states it directly. hypothesis: the evidence admits another reading; name it.
  resolved: it was active and later stopped mattering, as the evidence shows (for example a misunderstanding
  cleared up).
- Where two functions favour different options, "relations" says which wins, or "not settled" if the evidence
  does not decide it. Do not settle it by taste.
- Every verbal, behaviour and intervention item is cited by some function, or given a one-line reason in "notes".

## Step 4. Computational interpretation: "interpretation" and "unassigned_facts"

A fact describes the persuadee's position AT THE END of the conversation, since the decision is made after it.
An earlier state they withdrew (a doubt answered, a refusal reversed, a deferral dropped) stays in the evidence as an
"order" item of kind "reversal", and its function is "resolved". The field takes the end-of-conversation value,
and needs no gap when that value fits. "stated-amount" is "specific" when the persuadee commits to a concrete dollar
or cent amount, including by explicitly agreeing to an amount the persuader named ("yes, $0.20 is fine"); a share
without a number ("half", "my whole payment") is "unstated", with a vocabulary gap.

Only now read the library and vocabulary below. The program cannot write rules. A computational operation here is
a fact with an allowed value, plus a library rule that reads it. For EVERY function, including resolved ones:

{{"function": "F2", "facts": [{{"field": "money-worry", "value": "expressed", "evidence": "E2"}}],
 "rules": ["financial-strain-blocks-giving"], "gaps": []}}

- facts: the fact values this function sets. Each cites the one E item whose words justify it.
- rules: library rules that read those facts AND give the answer this function favours. A rule may also read
  facts set by other functions (for example amount-trumps-worry); list it under the function whose favoured answer
  it gives. A function with favours null, or a resolved function, needs no rule and has no gap for lacking one.
  A function that favours an option but has no rule giving that option from its facts has a "rule" gap.
- gaps: where the function cannot be carried faithfully: {{"kind": "vocabulary" | "rule" | "grammar", "field": the
  fact field the gap concerns, "note": "..."}}. A vocabulary gap always names its field. "field" is null only for a
  rule or grammar gap that concerns no single fact (for example a missing relation between two functions).
  - vocabulary: no field or allowed value says what the evidence says;
  - rule: the facts can be recorded, but no rule gives what the function favours, or no rule encodes a relation
    such as "F1 overrides F2";
  - grammar: the needed rule could not be written in this language even if the library were extended.
- NEVER close a gap by bending a fact. If the evidence does not meet a value's definition, record the value it
  does meet, and a gap. If no value fits (for example the evidence is between two values), record the closest
  value and a "vocabulary" gap naming the field; step 7 then labels every path through that fact as a gap.
- A field may be set by only one function. Every field of the vocabulary must be set exactly once, either by a
  function or in "unassigned_facts": [{{"field": ..., "value": ..., "evidence": "E3" or null, "gap": null or "note"}}]
  for fields no function asks for. Cite an E item whenever one supports the value, absence values included. The
  evidence is null only for an absence value with nothing to cite.

## What-ifs: "whatifs" (before the program)

Between 0 and 3. Write only what-ifs whose expected choice the functions already settle; an empty list is fine.
NEVER add, drop or reshape a function, or state a relation, in order to make a what-if possible: the what-ifs test
the functional specification, so they must not shape it. Each takes one function (a function may be used by more
than one what-if), changes ONE fact that function set to another allowed value, and states the
choice the FUNCTIONAL SPECIFICATION expects: {{"function": "F2", "field": "money-worry", "value": "absent",
"expect": "donate" | "give-nothing"}}. The expectation comes from the functions and their relations, not from
running rules in your head. Do not base one on a relation that is "not settled".

## Step 5. The program: "program"

The facts are the ones from step 4. A fact that cites an E item uses that item's exact words as its quote, absence
values included. Use the empty quote "" only for a fact with evidence null, which must be an absence value ({", ".join(sorted(g.ABSENCE))}).

(try ...): the rules from "interpretation", ordered by the functions' relations. The rules of a function that
overrides another come first. Where a relation is "not settled", order by the evidence that bears most directly on
the final act, and say so in "notes". Always end with side-with-the-group. The first rule that gives an answer
decides. Copy the group clause exactly. Write no rule, meaning or reads clause.

The program describes the decision; the runtime searches for the paths. Do not try to encode steps.

(decision donation
  (uses donation-illustrative-v1)
  (asks "After the conversation, did the persuadee donate, or give nothing?")
  (options donate give-nothing)
  (person (FIELD VALUE) (FIELD-words "QUOTE")
          ... one pair per field ...)
  {g.GROUP}
  (try RULE
       RULE
       ...
       side-with-the-group)
  (answer-with (first-rule-that-answers))
  (predict once))

## The library (read at step 4)

{g.LIBRARY_TEXT}

## The fact vocabulary (read at step 4; every field, one allowed value each)

{json.dumps(g.VOCAB, indent=1)}

## Output

For each conversation, one line of JSON, with the keys in this order:
{{"id": "<conversation id>", "evidence": [...], "unknown": [...], "functions": [...], "interpretation": [...],
 "unassigned_facts": [...], "whatifs": [...], "program": "...", "notes": "..."}}

Each conversation in your input file is one JSON line: {{"id": ..., "conversation": "speaker: text\\n..."}}.
'''

if __name__ == '__main__':
    (HERE / 'data' / 'claude' / 'INSTRUCTIONS.md').write_text(TEXT)
    print('wrote data/claude/INSTRUCTIONS.md,', len(TEXT), 'characters')
