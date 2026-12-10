"""Write pilot 03's instructions (the same generator as pilot 02's) in two files, so that step 3 is done without the library:

- PHASE1.md (steps 1–3: evidence and functions). Given to a subagent that never sees the library.
- PHASE2.md (step 4: facts, targets, gaps). Given to a different subagent, with the phase-1 records and the
  library.

    python instructions.py general-v2      # PHASE1.md, PHASE2.md (pilot 02 as run)
    python instructions.py general-v3      # PHASE2-general-v3.md (PHASE1.md is library-independent)
    python instructions.py general-v3 --r2 # PHASE2-general-v3-r2.md: each sentence stands on its own
    python instructions.py general-v3 --r3 # also: only a committed declaration is a statement of the choice
    python instructions.py general-v4      # PHASE2-general-v4.md: all revisions, plus facts recorded whether or not a rule reads them
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIBNAME = sys.argv[1] if len(sys.argv) > 1 else 'general-v2'
V4 = LIBNAME not in ('general-v1', 'general-v2', 'general-v3')   # v4 on: every revision below, as in the skills
R2 = V4 or '--r2' in sys.argv or '--r3' in sys.argv   # revision 2 (Norman, 2026-09-28): each sentence stands on its own
R3 = V4 or '--r3' in sys.argv   # revision 3 (Norman, 2026-09-28): only a committed declaration is a statement of the choice
LIBRARY = (HERE.parents[3] / f'lib/representation/functional-v0.1/library/{LIBNAME}.dsl').read_text()

SETTING = '''In an online study, a "persuader" asks a "persuadee" to donate part of their $2 task payment to the charity Save
the Children. You do not know what the persuadee finally did. Every turn of the conversation is numbered; cite
turns by that number.'''

PHASE1 = f'''# Phase 1: evidence and functions (pipeline steps 1–3)

{SETTING}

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

Each item: {{"id": "E1", "turn": 6, "speaker": "persuadee", "type": "verbal", "kind": "constraint", "words": "..."}}
- "words": exact words, character for character, from that numbered turn. "speaker" is whose turn it is. Quote the
  persuader when what they said or did matters to the decision, including what they asked for.
- For a task item from the setting, use "turn": null and describe it in "words".
- Every type must appear in some item or in "unknown": a list of type names, such as ["cross-case"].
- Record the persuadee's statements of their choice (refusals, promises, amounts, "I will ...") as evidence too.

## Step 3. Functions: "functions"

What parts of the evidence DID in the decision: roles, not factors. Not "money", but "needing the pay for bills
means it cannot be given away". No weights or orderings the evidence does not give.

Each: {{"id": "F1", "name": "...", "does": "what it takes in and what it does to the decision", "favours":
"donate-all" | "donate-a-little" | "give-nothing" | "donate" | null, "evidence": ["E2"], "status": "supported" |
"hypothesis" | "resolved"}}
- hypothesis: the evidence admits another reading; name it in "does". resolved: it was active, then stopped
  mattering (a doubt that was answered).
- Giving the whole $2 is donate-all; any smaller amount is donate-a-little.

## Output

One JSON line per conversation: {{"id": "...", "evidence": [...], "unknown": [...], "functions": [...], "notes": "..."}}

Each line of your input file is {{"id": ..., "conversation": "1 persuader: ...\\n2 persuadee: ..."}}.
'''

V3 = '' if LIBNAME in ('general-v1', 'general-v2') else '''
- `doubts-effect`: also write it when the person will take an option only with proof that it works, and has none
  by the end of the conversation.'''
DONATE = '' if LIBNAME in ('general-v1', 'general-v2') else ''' | "donate" (a choice to give with no amount
stated, such as "Yes, I would be happy to donate")'''

SENTENCES = '' if not R2 else '''
- **Each sentence stands on its own.** Write a fact about these options only when the sentence itself is about this
  choice. A sentence about another occasion (a future gift, another charity, another way to pay, the person's
  giving in general) is not a fact about these options, even when it comes right after a statement about them. Do
  not join two sentences into one fact unless the words join them.'''

STATEMENTS = '' if not R3 else '''
A statement of the choice is a **committed declaration** of what the person does about this ask: "I will donate
$1", "No thank you", "for today it would be $0". It is **not** any of the following, which are facts or
preferences about the person:
- a question about an amount ("Is $2 ok?", "Would .50 be ok?"): the person is considering that amount;
- interest ("I would be interested in donating");
- a condition ("If I donate ten cents, will you...?");
- how the gift would be paid ("I will use a money order").'''

ANYFACT = '' if not V4 else '''
- **Record facts and preferences whether or not a rule reads them.** Considering an amount (`considers`), worrying
  it is not enough (`worries-too-little`), interest (`interested-in`), asking about something (`asks-about`), and
  how the person would pay (`pays-by`) are facts about the person. If no predicate can state a fact, record a
  "predicate" gap. Record a "rule" gap only for a function that favours an option when no rule reads its facts
  toward that option.'''
V5 = LIBNAME not in ('general-v1', 'general-v2', 'general-v3', 'general-v4')
if V5:
    ANYFACT += '''
- Someone else's own gift to a kind of goal (for example the persuader saying what they give) is
  `(gave-example persuader KIND)`. Being moved by the need (guilt, sadness, "that is awful") is
  `(moved-by-need person KIND)`.
- `(requires person PROPERTY)` only for a property the words say this option lacks (for example "I'd rather donate
  locally" for a charity abroad). Never write it for a property the option has.
- Rejecting a claim, reason, source or the request is `(rejects person WHAT)`; leaving without a choice is
  `(leaves-undecided person)`; taking the task to be something else is `(takes-task-as person WHAT)`; an amount
  none of the options is, `(names-amount person AMOUNT)`; approving without committing, `(approves person WHAT)`.'''
V6 = V5 and LIBNAME != 'general-v5'
if V6:
    ANYFACT += '''
- Nothing to spare: when the words say the person has no money to spare or can barely meet their needs ("barely able
  to pay for my own rent", "I can't afford anything", "I'm poor"), write `(none-to-spare person money)`, or
  `task-pay` when the words name the payment. `needed-for` is for a need that still leaves some to spare.
- A deferral or refusal covers every option the words cover. "Right now I can't" defers any gift, so write it for
  each giving option, not only the whole.
- Never write a fact without a phase-1 function. If phase 1 missed something, say so in "notes" instead.
- Mark a fact as a hypothesis only when another reading is at least as plausible from the words **and** would change
  the fact. The plain meaning of a sentence is not a hypothesis.'''

FRAME_EXTRA = ' (part-of task-pay money)' if V6 else ''
V7 = V6 and LIBNAME != 'general-v6'
if V7:
    ANYFACT += '''
- Limited means that still leave a little to spare ("money is tight", "out of work"): `(means-limited person money)`,
  or `task-pay` when the words name it. A felt duty or obligation to help: `(feels-duty person KIND)`. Identifying
  with those in need, for example as a parent: `(moved-by-need person KIND)`. Also available: `seldom-gives`,
  `rapport-with`, `holds-choice`.
- **"carried"**: a function with no fact and no gap because the end of the conversation settled it (a doubt that was
  answered), or because the task's fixed options and world facts already state it. Record
  `{"function": "F1", "by": "end-state" | "task", "note": "why"}`. Every function has facts, a gap, or a "carried"
  entry.'''

PHASE2 = f'''# Phase 2: facts, targets and gaps (pipeline step 4)

{SETTING}

You receive each conversation together with its phase-1 record, which holds the evidence items and the functions,
written by someone who had not seen the rules. **Do not change, add or remove evidence items or functions.** Your
job is to describe the person's situation in the shared library's **person** predicates.

The rules are shared by every decision and are maintained separately. **You never write a rule.** The runtime's
search finds what follows from the facts. The fixed part of every program is:

```
(options
  (donate-all      (costs task-pay)   (serves helping-children-abroad))
  (donate-a-little (costs small-part) (serves helping-children-abroad))
  (give-nothing    (costs nothing)))
world facts: (part-of small-part task-pay) (small small-part)
             (kind-of helping-children-abroad helping-children) (kind-of helping-children-abroad charity){FRAME_EXTRA}
```

**"facts"**: for each function, the person facts that state what it takes in.
{{"atom": "(needed-for task-pay essentials)", "function": "F2", "evidence": "E6", "hypothesis": null}}
- Only predicates declared `person` in the library, with the declared number of arguments. Use `person` for the
  persuadee and `persuader` for the persuader. Use the option names above; use `task-pay` for the $2 payment and
  `small-part` for a small part of it. Where the words name something else (for example their weekly paycheck),
  give it a plain name (`weekly-paycheck`). Do not make it `task-pay` unless the words tie it there.
- Each fact cites the ONE phase-1 evidence item whose words state it. Write only what the words state. A fact is
  never a way to make a rule fire.{SENTENCES}
- Write the state at the end of the conversation. A doubt that was answered is not a doubt.
- `asks-for`: write only the request still standing at the end of the conversation, the last one the persuadee
  answered. Earlier requests that were replaced are not facts.{V3}
- If the words admit another reading that would change the fact, set "hypothesis": "the other reading". Use at
  most 6 per conversation.
- Preferences are facts too, for example `(values person helping-children)`, when the words say the person cares
  about that goal.{ANYFACT}

**"targets"**: the persuadee's statements of their choice, from the phase-1 evidence.{STATEMENTS}
{{"option": "donate-all" | "donate-a-little" | "give-nothing"{DONATE}, "evidence": "E2"}}. A target is NEVER also
written as a fact.

**"gaps"**: a function that the library cannot carry.
- {{"function": "F3", "kind": "predicate", "note": "..."}}: no person predicate can state what it takes in. Say
  what one would need to state.
- {{"function": "F3", "kind": "rule", "note": "..."}}: the facts can be written, but no rule reads them toward
  what the function favours. Say what a general rule would need to conclude, in words that name no domain.
Every function except resolved ones has facts, a gap, or both.

## The shared library ({LIBNAME})

```racket
{LIBRARY}
```

## Output

One JSON line per conversation: {{"id": "...", "facts": [...], "targets": [...], "gaps": [...], "carried": [...], "notes": "..."}}

Your inputs are the conversations file and the phase-1 records file; match them by "id".
'''

if __name__ == '__main__':
    (HERE / 'PHASE1.md').write_text(PHASE1)
    (HERE / ('PHASE2.md' if LIBNAME == 'general-v2' else (f'PHASE2-{LIBNAME}.md' if V4 else f'PHASE2-{LIBNAME}{"-r3" if R3 else "-r2" if R2 else ""}.md'))).write_text(PHASE2)
    assert '(rule ' not in PHASE1 and '(predicate ' not in PHASE1   # phase 1 carries nothing of the library
    print('wrote PHASE1.md', len(PHASE1), 'and PHASE2.md', len(PHASE2), 'characters')
