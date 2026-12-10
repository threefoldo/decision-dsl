---
name: decision-evidence-matrix
description: >-
  Steps 1–2 of the historical seven-step decision pipeline: collect available material about one human decision and extract the
  evidence matrix — numbered evidence items, each typed and quoted exactly, with every evidence type checked and the
  missing ones written `unknown`. Use for a legacy evidence matrix or its pilot contract;
  new staged discovery extraction uses decision-observation-stage.
metadata:
  version: "1.1"
---

# Evidence matrix (pipeline steps 1–2)

Part of `decision-pipeline`. Output: the record's `evidence` and `unknown` fields.

For new two-loop work, follow [decision-observation-stage](../decision-observation-stage/SKILL.md).
It may reuse the provenance and missingness practices here, but overrides legacy outcome hiding,
evidence deduplication, and any extraction criteria based on available rules.

## Step 1: collect

List what the source contains before reading it for meaning:
- **the task**: what the person had to decide, the options, and the limits the setting imposes;
- **the person's own words and actions**, numbered in the order they occur (turns, entries, paragraphs);
- **what others did** to the person: questions, arguments, offers, pressure. Anything that changed the person's
  situation may be an intervention.

Never include the final outcome. If the source contains it, remove it before you start.

## Step 2: extract

Go through the source once for each type below. Record an item whenever something bears on **what the person had to
do, or did, to reach a choice**. Record it even if you are unsure of its role; step 3 decides the role.

| type | look for | kinds (free text, suggested) |
|---|---|---|
| `task` | the options, what is asked, limits set by the situation | option, ask, constraint |
| `behaviour` | what the person did: asked for information, compared, revised, stopped, changed the subject | search, comparison, revision, stopping |
| `verbal` | what the person said about the decision | commitment, goal, constraint, preference, consideration, question, explanation, feeling, confidence, misunderstanding, refusal |
| `order` | what came first, what was revisited, where they changed their mind | sequence, reversal, revisit |
| `context` | circumstances outside the task: history, obligations, habits | history, habit, circumstance |
| `intervention` | something someone else said or did, and the person's response | prompt → response |
| `cross-case` | other decisions by the same person | regularity |
| `exception` | a place where an apparent regularity did not hold | exception |

Each item:

```json
{"id": "E4", "turn": 5, "speaker": "decision-maker", "type": "verbal", "kind": "consideration",
 "words": "Is the smaller car enough for three kids?"}
```

- `words`: copied character for character from that turn. Keep the source's own spelling and punctuation.
- `turn`: the number of the turn or entry, as numbered in step 1. Use `null` for task items taken from the setting.
- `speaker`: whose words these are. Usually the decision-maker. Quote someone else when what they said or did
  matters to the decision, for example a request, an offer, or information they gave.
- `kind`: a short label. Distinguish a **commitment** ("I'll take it"), a **consideration** ("Is this one
  enough?"), and a **question**. Only a commitment can later be a statement of the choice.
- An `order`, `intervention` or `exception` item may reuse the words of a `verbal` item from the same turn. Name
  the other turn in `kind` (for example `"kind": "follows the seller's discount, turn 7→8"`).
- One item per distinct piece of evidence. When two quotes say the same thing, keep the clearer one and note the
  other's turn in `kind`.

After the pass, **every type must appear either in at least one item or in `unknown`**. `unknown` is a list of type
names, such as `["cross-case"]`, meaning "checked, and the source has nothing".

## What not to do

- Do not interpret. "I need that money for rent" is a `verbal` / `constraint` item, not "cannot afford the
  option". That is step 3.
- Do not skip evidence that seems to point the "wrong" way. Enthusiasm and a stated constraint both go in.
- Do not paraphrase inside `words`, and do not merge two sentences into one item.
