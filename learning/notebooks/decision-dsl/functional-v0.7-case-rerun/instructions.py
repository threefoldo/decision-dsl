"""Write CASE.md, the instructions for agent decision-case-knowledge (step 4, functional-v0.7). Based on the v0.3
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
LIBDIR = HERE.parents[3] / 'lib/representation/functional-v0.7/library'
SCENARIO = sys.argv[1] if len(sys.argv) > 1 else 'pfg-donation-v6'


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
    TEXT = f'''# Step 4: case knowledge for one decision (functional-v0.7; agent decision-case-knowledge)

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

## What you write: seven kinds of case knowledge (Norman, 2026-09-30)

**Ask first whether a sentence is a statement:** is the speaker declaring their own position on this decision (what
they will do, how they judge this recipient or gift, why), or a claim the decision rests on? If so, it is a
**statement** (next section), and it is never also written as another kind. Otherwise it goes in one of six lists,
using a **person** predicate of that kind:

| Kind | What it is | Examples |
|---|---|---|
| event | something that happened; it cannot change | "I cancelled it", "I just had a baby", the persuader's request |
| state | how the person is now, including **every feeling** | "I feel good about this", "that is so sad", "I'm short on cash" |
| belief | a view of the world **in general**, not said about this decision | "charities spend a lot on salaries", said in general |
| preference | a ranking or a **want**, even a want said in answer to the ask | "I'd rather donate locally", "I don't want to donate" |
| habit | a regular pattern of the person's own acts | "every year I give to St Jude", "I seldom give" |
| bias | a systematic tendency in evaluating; usually a hypothesis | anchoring on the first amount named |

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
- A requirement the person considers **met** ("most of the money reaches the children, so fine"), said about this
  gift, is a **judgment** `(approves person helping-children-abroad)`, not `requires`. Write `requires` only for a
  property the words say this option lacks.
- `believes-effective` and `doubts-effect` are **beliefs**, for views of options in general. Trust or doubt said
  about **this** gift or recipient is a judgment (`approves`, `doubts`), a statement.
- Distrust of a whole kind of recipient, said in general ("I don't trust non-profits"), is `(distrusts person
  charity)`, a belief. It does not contradict approving this charity.

## Statements: the participants' own declarations about this decision

```json
"statements": {{
  "choice":   [{{"option": "donate-a-little", "evidence": "E12", "by": "person"}},
               {{"option": "donate-a-little", "evidence": "E11", "by": "persuader"}}],
  "reason":   [{{"for": "E20", "says": "suspects the asker gains from the gift", "evidence": "E20"}}],
  "judgment": [{{"atom": "(doubts person helping-children-abroad)", "evidence": "E8"}}],
  "claim":    [{{"says": "already gives to children's charity in the United States", "by": "person", "evidence": "E8"}}]
}}
```

- **choice:** a committed declaration of what the speaker does ("I like to donate 0.40", "No, thank you", "for today
  it would be $0"), with `by`. The persuader's own declared amount ("I think I will donate .40") is a choice `by:
  persuader`. Match the option from the declared amount: any amount below $2 is `donate-a-little`, $2 is
  `donate-all`, $0 is `give-nothing`, and a committed gift with no amount is `donate`.
- **reason:** a ground the speaker gives for a choice. `for` is the evidence id of that choice, and `says` is the
  reason in a few plain words. It may share the choice's sentence ("Maybe you are getting something if I donate, but
  no"). **A stated reason is the explanation: never record a rule gap for it.**
- **judgment:** of this recipient or gift, as `(approves person X)` ("they do great work", "that sounds great") or
  `(doubts person X)` ("I don't know if it would actually go to a foundation"). X is the goal
  (`helping-children-abroad`) or an option.
- **claim:** a statement of fact the decision rests on, as said, with `by` ("I donate to children charity right here
  in the United States already"; persuader: "The payment for this HIT is 30 cents"; "St Jude is for the kids as
  well" said while refusing).

These are **not** statements: a question ("Is $2 ok?": considering, perhaps worried it is too little), interest or a
want (preference), a feeling (state), the means of payment (preference).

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
[...], "habits": [...], "biases": [...], "statements": {{"choice": [...], "reason": [...], "judgment": [...], "claim": [...]}}, "gaps": [...],
"carried": [...], "set_aside": [...], "notes": "..."}}, with "statements" as above. Match inputs by "id"; if an id appears twice in an input file, use the last.
'''
    (HERE / 'CASE.md').write_text(TEXT)
    
    print('wrote CASE.md,', len(TEXT), 'characters;', sum(map(len, preds.values())), 'person predicates')
