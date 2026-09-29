---
name: decision-evidence-matrix
description: >-
  Steps 1–2 of the decision pipeline: collect everything available about one human decision and extract the
  Function Evidence Matrix — numbered evidence items, each typed and quoted exactly, with every evidence type
  checked and the missing ones written `unknown`. Use before writing a functional specification or a DSL program
  for a person, or when asked to "extract the evidence" or "build the evidence matrix".
---

# Function Evidence Matrix (pipeline steps 1–2)

Part of `decision-pipeline`. Output: the record's `evidence` and `unknown` fields.

## Step 1: collect

List what the source contains before reading for meaning:
- the **task**: what the person was asked to decide, the options, and the constraints the setting imposes;
- the **person's own turns or actions**, numbered in order;
- **what others did** to the person: questions, arguments, offers. Anything that changed the person's situation
  may be an intervention.

Never include the final outcome. If the source contains it, stop and remove it first.

## Step 2: extract

Go through the source once for each type below. Record an item whenever something bears on **what the person had to
do, or did, to reach a choice**. Record it even if you are unsure of its role; its role is decided in step 3.

| type | look for | kinds (free text, suggested) |
|---|---|---|
| `task` | options, what is asked, limits set by the situation | option, ask, constraint |
| `behaviour` | what the person did: asked for information, compared, revised, stopped, changed the subject | search, comparison, revision, stopping |
| `verbal` | what the person said about the decision | promise, goal, constraint, preference, explanation, feeling, confidence, misunderstanding, refusal |
| `order` | what came first, what was revisited, where they changed their mind | sequence, reversal, revisit |
| `context` | circumstances outside the task: history, obligations, prior habits | history, habit, circumstance |
| `intervention` | a change made by someone else, and the person's response to it | prompt → response |
| `cross-case` | other decisions by the same person | regularity |
| `exception` | a place where an apparent regularity did not hold | exception |

Each item:

```json
{"id": "E4", "turn": 5, "type": "verbal", "kind": "promise",
 "words": "I will happily donate my whole payment for this task. :)"}
```

- `words`: copied character for character from the person's turn. For `order` and `intervention`, quote the
  person's words at the point that matters, and name the other turn in `kind` (for example
  `"kind": "follows persuader's clarification, turn 4→5"`).
- `turn`: the turn number, as the source numbers it. Use `null` for task items taken from the setting.
- `speaker`: whose words these are. Usually the decision-maker. An `intervention` or `context` item may quote
  another speaker, for example what the persuader said or did, when a fact about them matters to the decision.
- An `order`, `intervention` or `exception` item may reuse the words of a `verbal` item from the same turn.
- One item per distinct piece of evidence. Two quotes saying the same thing: keep the clearer one and note the
  other's turn in `kind`.

After the pass, **every one of the eight types must appear either in at least one item or in `unknown`**. `unknown`
is a list of type names, `["cross-case"]`, meaning "checked, and the source has nothing": for example `cross-case` for a single conversation.

## What not to do

- Do not interpret. "as I have bills to pay" is a `verbal` / `constraint` item, not "financial strain blocks
  giving". That is step 3.
- Do not skip evidence that seems to point the "wrong" way. Enthusiasm and a stated money problem both go in.
- Do not paraphrase inside `words`.
