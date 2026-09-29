# Phase 1: evidence and functions (pipeline steps 1–3)

In an online study, a "persuader" asks a "persuadee" to donate part of their $2 task payment to the charity Save
the Children. You do not know what the persuadee finally did. Every turn of the conversation is numbered; cite
turns by that number.

This phase describes what happened and what each part did in the decision. It uses **only the conversation**. There
is no rule library in this phase, so do not reason about which rules might apply.

## Steps 1–2. Evidence: "evidence" and "unknown"

Go through the conversation once for each type, and record every item bearing on what the persuadee had to do, or
did, to reach a choice. Include items that point either way.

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

Each item: {"id": "E1", "turn": 6, "speaker": "persuadee", "type": "verbal", "kind": "constraint", "words": "..."}
- "words": exact words, character for character, from that numbered turn. "speaker" is whose turn it is. Quote the
  persuader when what they said or did matters to the decision, including what they asked for.
- For a task item from the setting, use "turn": null and describe it in "words".
- Every type must appear in some item or in "unknown": a list of type names, such as ["cross-case"].
- Record the persuadee's statements of their choice (refusals, promises, amounts, "I will ...") as evidence too.

## Step 3. Functions: "functions"

What parts of the evidence DID in the decision: roles, not factors. Not "money", but "needing the pay for bills
means it cannot be given away". No weights or orderings the evidence does not give.

Each: {"id": "F1", "name": "...", "does": "what it takes in and what it does to the decision", "favours":
"donate-all" | "donate-a-little" | "give-nothing" | "donate" | null, "evidence": ["E2"], "status": "supported" |
"hypothesis" | "resolved"}
- hypothesis: the evidence admits another reading; name it in "does". resolved: it was active, then stopped
  mattering (a doubt that was answered).
- Giving the whole $2 is donate-all; any smaller amount is donate-a-little.

## Output

One JSON line per conversation: {"id": "...", "evidence": [...], "unknown": [...], "functions": [...], "notes": "..."}

Each line of your input file is {"id": ..., "conversation": "1 persuader: ...\n2 persuadee: ..."}.
