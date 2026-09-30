"""Write CASE.md, the instructions for agent decision-case-knowledge (step 4, functional-v0.6). Based on the v0.3
re-run's phase-2 instructions, which were pilot 02's
with one change: facts are written at their turn, including positions the person later reversed, because the
library now weighs reasons by when the person came to them. Phase 1 is the same library-blind PHASE1.md as the
functional-v0.1 pilots.

PHASE2.md gives, in order:
- the scenario (options and world facts) from the scenario library;
- the categories (skill decision-computational-interpretation);
- statements as hard constraints;
- the person predicates of the layered library, grouped by category;
- the rules, for reference.

    python instructions.py pfg-donation-v1
"""
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIBDIR = HERE.parents[3] / 'lib/representation/functional-v0.6/library'
SCENARIO = sys.argv[1] if len(sys.argv) > 1 else 'pfg-donation-v5'


def chain(name):
    """The library files from global to scenario."""
    text = (LIBDIR / f'{name}.dsl').read_text()
    m = re.search(r'\(extends ([\w-]+)\)', text)
    return (chain(m.group(1)) if m else []) + [(name, text)]


if __name__ == '__main__':
    layers = chain(SCENARIO)
    preds = {}
    for _, text in layers:
        for m in re.finditer(r'\(predicate ([\w-]+) (\d+) person \(category (\w+)\) \(says "([^"]*)"\)\)', text):
            preds.setdefault(m.group(3), []).append(f'`({m.group(1)} ...)` [{m.group(2)}]: {m.group(4)}')
    statements = [f'`({m.group(1)} ...)` [{m.group(2)}]: {m.group(3)}'
                  for _, text in layers for m in re.finditer(r'\(predicate ([\w-]+) (\d+) statement \(says "([^"]*)"\)\)', text)]
    scenario_text = '\n\n'.join(t for _, t in layers[1:])
    order = ['event', 'state', 'belief', 'preference', 'habit', 'bias']
    vocab = '\n'.join(f'**{c}**\n' + '\n'.join(f'- {p}' for p in preds.get(c, [])) + '\n' for c in order if c in preds)
    rules = '\n\n'.join(f'```racket\n{text}\n```' for name, text in layers if '(rule ' in text)
    TEXT = f'''# Step 4: case knowledge for one decision (functional-v0.6; agent decision-case-knowledge)

In an online study, a "persuader" asks a "persuadee" to donate part of their $2 task payment to the charity Save the
Children. You do not know what the persuadee finally did. You receive each conversation with its evidence matrix (step 2) and functional specification (step 3)
(both written by agents that had not seen the library). **Do not change, add or remove
evidence items or functions.**

## What is already given (universal, not yours to write)

Rules (global), domain knowledge, and this scenario's options and world facts are universal at their level: none
of it is unique to one person or one time. You never write any of it. The scenario:

```racket
{scenario_text}
```

## What you write: case knowledge, one list per kind

Every item about the person uses a **person** predicate, and goes in the list of that predicate's kind.

| Category | What it is | Test |
|---|---|---|
| event | something that happened; it cannot change | could it be dated in the past, and would a later sentence only add to it? |
| state | holds now, and can change | does "…still?" make sense? |
| belief | what the person takes to be true | could it be right or wrong about the world? |
| preference | ranks options or features; flexible. **Wants and feelings are preferences** ("I don't want to donate", "that is so sad") | a want, a feeling, or "I'd rather…"? |
| habit | a regular pattern of the person's own acts ("I seldom give", "every year I give to…") | a frequency word, or "stopped/started X-ing"? |
| bias | a systematic tendency in how the person evaluates | would it apply to any choice? usually a hypothesis |

Lists: "events", "states", "beliefs", "preferences", "habits", "biases". Each item: `{{"atom": "(needed-for task-pay
essentials)", "function": "F2", "evidence": "E6", "hypothesis": null, "alternative": null, "because": []}}`.
- Use `person` for the persuadee and `persuader` for the persuader. Use the scenario's names (`task-pay`,
  `small-part`, `money`, the option names).
- Each fact cites the ONE evidence item whose exact words state it. Write only what the words state.
- Each sentence stands on its own.
- **Write every position where it was said, including those the person later reversed.** The runtime knows each
  item's turn from its evidence. "Maybe, not right now" (turn 10) and then "okay lets do $1" (turn 12) are both
  recorded: the deferral as a preference, the $1 as a statement. Do not drop an earlier position, and do not merge.
- **Record every event the words state,** whether or not a rule reads it: what the person did, stopped, started or
  went through, and what others did. "I have that for monthly donation with them but I cancelled it at the moment
  since I just had a baby" is three events and a state: `(has-given-to person helping-children-abroad)`,
  `(stopped-giving person helping-children-abroad)`, `(life-event person new-baby)`, and the money being saved for the
  baby. A predicate gap is only for what no predicate can state at all.
- **Record the causes the person gives** ("because", "since", "so", "that's why") as `"because": ["(atom)", ...]` on
  the item they explain. Each cause must be an item of its own. Above, the stopped gift has
  `"because": ["(life-event person new-baby)"]`.
- **Every evidence item is used or set aside.** Each item of the evidence matrix is cited by an item, a statement or a
  gap, or listed in "set_aside" as `{{"evidence": "E19", "why": "thanks, no bearing"}}`.
- The persuader's request is an event: `(asks-for persuader OPTION)` when it names an amount, `(asks-for-some
  persuader GOAL)` when it does not. Record each request whose words are in the evidence. If no function
  covers it, cite the function it bears on most closely.
- **One fact per sentence, about what the sentence is about.** "I don't know if it would actually go to a
  foundation" is a doubt about the recipient. Write it once. If the only predicate takes an option, write it for
  each option it covers, and say in "notes" that the vocabulary forced the copy.
- Never write a summary such as "a reason for" or "a reason against". Write what the words state, in its category.
  The rules decide what follows from it.
- Do not write a fact that only repeats a statement of the choice (for example `holds-choice` citing the same
  words as a target).
- A **hypothesis** only when another reading is at least as plausible **and** would change the fact.
- **Events are fixed:** an event is never a plain hypothesis. If the reading of an event is uncertain, give the other
  reading in "alternative" (for example the request named `donate-all` rather than `donate-a-little`).
- A refusal, deferral or limit covers every option the words cover.
- A requirement the person considers **met** ("most of the money reaches the children, so fine") is a belief that
  the option works (`believes-effective`), not `requires`. Write `requires` only for a property the words say this
  option lacks.
- Distrust of a whole kind of recipient ("I don't trust non-profits") is `(distrusts person charity)`, a belief. It
  does not contradict approving the cause.

## Statements: hard constraints, never facts

- **"statements.choice"**: a committed declaration of what the person does: "I'll give $1", "No, thank you",
  "for today it would be $0". `{{"option": "donate-all" | "donate-a-little" | "give-nothing" | "donate", "evidence":
  "E9"}}`. `donate` means a committed gift with no amount. Questions ("Is $2 ok?"), interest, conditions, wants
  ("I don't want to") and the means of payment are **not** statements. They are facts.
- **"statements.approval"**: the person's approval of **this** option or recipient: "they do great work", "yes, go
  ahead". `{{"atom": "(approves person helping-children-abroad)", "evidence": "E4"}}`. Write it about the option's
  goal (`helping-children-abroad`) or about an option. A remark about the person's own giving elsewhere is a habit or
  preference, not an approval.

A statement is never also written as a fact.

## Gaps and carried

- `{{"function": "F3", "kind": "predicate" | "rule", "note": "..."}}`: no person predicate can state it, or no rule
  reads its facts toward what the function favours.
- `{{"function": "F1", "by": "end-state" | "task", "note": "..."}}` in "carried": settled by the end of the
  conversation, or already stated by the scenario.
- Every function has facts, a gap, or a "carried" entry.

## The person predicates, by category

{vocab}
Statements (never facts): {'; '.join(statements)}

## The rules (for reference)

{rules}

## Output

One JSON line per conversation: {{"id": "...", "events": [...], "states": [...], "beliefs": [...], "preferences":
[...], "habits": [...], "biases": [...], "statements": {{"choice": [...], "approval": [...]}}, "gaps": [...],
"carried": [...], "set_aside": [...], "notes": "..."}}. Match inputs by "id"; if an id appears twice in an input file, use the last.
'''
    (HERE / 'CASE.md').write_text(TEXT)
    
    print('wrote CASE.md,', len(TEXT), 'characters;', sum(map(len, preds.values())), 'person predicates')
