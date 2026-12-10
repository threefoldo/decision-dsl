"""Write INSTRUCTIONS.md for the pilot's subagents: pipeline steps 1–4 (skills .claude/skills/decision-*),
specialized to the PersuasionForGood donation decision and the shared library general-v1.

    python instructions.py                         # general-v1 -> INSTRUCTIONS.md (the first run)
    python instructions.py general-v2 v2           # general-v2 -> v2/INSTRUCTIONS.md
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIBNAME = sys.argv[1] if len(sys.argv) > 1 else 'general-v1'
OUT = HERE / (sys.argv[2] if len(sys.argv) > 2 else '.') / 'INSTRUCTIONS.md'
LIBRARY = HERE.parents[3] / f'lib/representation/functional-v0.1/library/{LIBNAME}.dsl'

FRAME = '''(options
  (donate-all      (costs task-pay)   (serves helping-children-abroad))
  (donate-a-little (costs small-part) (serves helping-children-abroad))
  (give-nothing    (costs nothing)))
world facts: (part-of small-part task-pay) (small small-part)
             (kind-of helping-children-abroad helping-children) (kind-of helping-children-abroad charity)'''

ASKS = ('' if LIBNAME == 'general-v1' else '''
- `asks-for`: write only the request still standing at the end of the conversation, the last one the persuadee
  answered. Earlier requests that were replaced are not facts.''')

TEXT = f'''# Instructions: evidence, functions and facts for one donation decision

In an online study, a "persuader" asks a "persuadee" to donate part of their $2 task payment to the charity Save
the Children. You do not know what the persuadee finally did. For each conversation, work through the steps IN
ORDER, finishing each before the next. Steps 1–3 use only the conversation: do not read the library section until
step 4.

Every turn of the conversation is numbered. Cite turns by that number.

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

Each item: {{"id": "E1", "turn": 6, "speaker": "persuadee", "type": "verbal", "kind": "constraint", "words": "..."}}
- "words": exact words, character for character, from that numbered turn. "speaker" is whose turn it is. Quote
  the persuader only when what they said or did matters to the decision.
- For a task item from the setting, use "turn": null and describe it in "words".
- Every type must appear in some item or in "unknown": a list of type names, such as ["cross-case"].

## Step 3. Functions: "functions" (without the library)

What parts of the evidence DID in the decision: roles, not factors. Not "money", but "needing the pay for bills
means it cannot be given away". No weights or orderings the evidence does not give.

Each: {{"id": "F1", "name": "...", "does": "what it takes in and what it does to the decision", "favours":
"donate-all" | "donate-a-little" | "give-nothing" | "donate" | null, "evidence": ["E2"], "status": "supported" |
"hypothesis" | "resolved"}}
- hypothesis: the evidence admits another reading; name it in "does". resolved: it was active, then stopped
  mattering (a doubt that was answered).

## Step 4. Facts, targets and gaps (now read the library)

The rules are shared by every decision and are maintained separately. **You never write a rule.** You describe this
person's situation in the library's **person** predicates, and the runtime's search finds what follows. The fixed
part of every program is:

```
{FRAME}
```

**"facts"**: for each function, the person facts that state what it takes in.
{{"atom": "(needed-for task-pay essentials)", "function": "F2", "evidence": "E6", "hypothesis": null}}
- Only predicates declared `person` in the library, with the declared number of arguments. Use `person` for the
  persuadee and `persuader` for the persuader. Use the option names above; use `task-pay` for the $2 payment and
  `small-part` for a small part of it. Where the person's words name something else (for example their weekly
  paycheck), give it a plain name (`weekly-paycheck`). Do not make it `task-pay` unless the words tie it there.
- Each fact cites the ONE evidence item whose words state it. Write only what the words state. A fact is never a
  way to make a rule fire.
- Write the state at the end of the conversation. A doubt that was answered is not a doubt.
- If the words admit another reading that would change the fact, set "hypothesis": "the other reading". Use at
  most 6 per conversation.
- Preferences are facts too, for example `(values person helping-children)`, when the words say the person cares
  about that goal.{ASKS}

**"targets"**: the persuadee's statements of their choice: refusals, promises, stated amounts, "I will ...".
{{"option": "donate-all" | "donate-a-little" | "give-nothing", "evidence": "E2"}}. A target is NEVER also written
as a fact. Giving the whole $2 is donate-all; any smaller amount is donate-a-little.

**"gaps"**: a function that the library cannot carry.
- {{"function": "F3", "kind": "predicate", "note": "..."}}: no person predicate can state what it takes in. Say
  what one would need to state.
- {{"function": "F3", "kind": "rule", "note": "..."}}: the facts can be written, but no rule reads them toward
  what the function favours. Say what a general rule would need to conclude, in words that name no domain.
Every function except resolved ones has facts, a gap, or both.

## The shared library (read at step 4)

```racket
{LIBRARY.read_text()}
```

## Output

One JSON line per conversation, keys in this order:
{{"id": "...", "evidence": [...], "unknown": [...], "functions": [...], "facts": [...], "targets": [...],
"gaps": [...], "notes": "..."}}

Each line of your input file is {{"id": ..., "conversation": "1 persuader: ...\\n2 persuadee: ..."}}.
'''

if __name__ == '__main__':
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(TEXT)
    print('wrote', OUT.relative_to(HERE), len(TEXT), 'characters')
