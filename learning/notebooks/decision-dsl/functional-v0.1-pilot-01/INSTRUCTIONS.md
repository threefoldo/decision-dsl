# Instructions: evidence, functions and facts for one donation decision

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

Each item: {"id": "E1", "turn": 6, "speaker": "persuadee", "type": "verbal", "kind": "constraint", "words": "..."}
- "words": exact words, character for character, from that numbered turn. "speaker" is whose turn it is. Quote
  the persuader only when what they said or did matters to the decision.
- For a task item from the setting, use "turn": null and describe it in "words".
- Every type must appear in some item or in "unknown": a list of type names, such as ["cross-case"].

## Step 3. Functions: "functions" (without the library)

What parts of the evidence DID in the decision: roles, not factors. Not "money", but "needing the pay for bills
means it cannot be given away". No weights or orderings the evidence does not give.

Each: {"id": "F1", "name": "...", "does": "what it takes in and what it does to the decision", "favours":
"donate-all" | "donate-a-little" | "give-nothing" | "donate" | null, "evidence": ["E2"], "status": "supported" |
"hypothesis" | "resolved"}
- hypothesis: the evidence admits another reading; name it in "does". resolved: it was active, then stopped
  mattering (a doubt that was answered).

## Step 4. Facts, targets and gaps (now read the library)

The rules are shared by every decision and are maintained separately. **You never write a rule.** You describe this
person's situation in the library's **person** predicates, and the runtime's search finds what follows. The fixed
part of every program is:

```
(options
  (donate-all      (costs task-pay)   (serves helping-children-abroad))
  (donate-a-little (costs small-part) (serves helping-children-abroad))
  (give-nothing    (costs nothing)))
world facts: (part-of small-part task-pay) (small small-part)
             (kind-of helping-children-abroad helping-children) (kind-of helping-children-abroad charity)
```

**"facts"**: for each function, the person facts that state what it takes in.
{"atom": "(needed-for task-pay essentials)", "function": "F2", "evidence": "E6", "hypothesis": null}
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
  about that goal.

**"targets"**: the persuadee's statements of their choice: refusals, promises, stated amounts, "I will ...".
{"option": "donate-all" | "donate-a-little" | "give-nothing", "evidence": "E2"}. A target is NEVER also written
as a fact. Giving the whole $2 is donate-all; any smaller amount is donate-a-little.

**"gaps"**: a function that the library cannot carry.
- {"function": "F3", "kind": "predicate", "note": "..."}: no person predicate can state what it takes in. Say
  what one would need to state.
- {"function": "F3", "kind": "rule", "note": "..."}: the facts can be written, but no rule reads them toward
  what the function favours. Say what a general rule would need to conclude, in words that name no domain.
Every function except resolved ones has facts, a gap, or both.

## The shared library (read at step 4)

```racket
;; general-v1: illustrative rules for functional-v0.1. No rule mentions a domain (money, charity, donation);
;; domain words appear only as constants in programs. Written 2026-09-28 from three hand-worked conversations
;; (design/functional-v0.1/NOTE.md §3). Untested on any outcome.
(library general-v1
  (constants essentials nothing)

  ;; evidence about the people in the decision (open world: absent means unknown)
  (predicate needed-for 2 person (says "resource ?1 is needed for ?2"))
  (predicate contributes-regularly 2 person (says "?1 already contributes regularly to kind of goal ?2"))
  (predicate values 2 person (says "?1 values goal ?2"))
  (predicate same-situation 2 person (says "?1 is in the same situation as ?2"))
  (predicate takes 2 person (says "?1 takes option ?2"))
  (predicate moves-action-later 2 person (says "?1 moves the action ?2 outside the decision setting"))
  (predicate puts-first 2 person (says "?1 puts ?2 first"))

  ;; the options and general knowledge (closed world)
  (predicate costs 2 world (says "option ?1 costs ?2"))
  (predicate serves 2 world (says "option ?1 serves goal ?2"))
  (predicate part-of 2 world (says "?1 is a part of ?2"))
  (predicate small 1 world (says "?1 is small"))

  ;; only rules conclude these (closed world)
  (predicate not-free 1 derived (says "?1 is not free to spend"))
  (predicate ruled-out 1 derived (says "option ?1 is ruled out"))
  (predicate need-met 1 derived (says "the need behind goal ?1 is already met"))
  (predicate affordable 1 derived (says "option ?1 costs only what is free to spend"))
  (predicate has-reason 1 derived (says "the person has a reason to take option ?1"))

  (rule essentials-first
    (says "Something needed for essentials is not free to spend on anything else.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (when (needed-for ?r essentials))
    (then (add (not-free ?r))))

  (rule large-part-is-not-free
    (says "A part of something not free to spend is not free either, unless the part is small.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (when (not-free ?r) (part-of ?p ?r) (no (small ?p)))
    (then (add (not-free ?p))))

  (rule cannot-pay
    (says "An option that costs something not free to spend is ruled out.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (when (option ?o) (costs ?o ?r) (not-free ?r))
    (then (add (ruled-out ?o))))

  (rule already-covered
    (says "Someone who already contributes regularly to a kind of goal treats a new request for it as covered.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (when (contributes-regularly person ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (need-met ?g))))

  (rule no-reason-to-pay
    (says "An option whose goal's need is already met is ruled out.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (when (option ?o) (serves ?o ?g) (need-met ?g))
    (then (add (ruled-out ?o))))

  (rule moved-outside-the-setting
    (says "An action the person moves outside the decision setting is often not taken.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (when (moves-action-later person ?o))
    (then (add (ruled-out ?o))))

  (rule affordable-if-free
    (says "An option is affordable when what it costs is free to spend.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (when (option ?o) (costs ?o ?r) (no (not-free ?r)))
    (then (add (affordable ?o))))

  (rule reason-from-a-valued-goal
    (says "An option that serves a goal the person values gives them a reason to take it.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (when (option ?o) (serves ?o ?g) (values person ?v) (kind-of ?g ?v))
    (then (add (has-reason ?o))))

  (rule reason-from-a-peer
    (says "Someone in the same situation taking an option gives the person a reason to take it too.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (when (takes ?p ?o) (same-situation ?p person) (option ?o))
    (then (add (has-reason ?o))))

  (rule take-an-affordable-option-with-a-reason
    (says "Take an option that is affordable, that the person has a reason for, and that is not ruled out.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (when (has-reason ?o) (affordable ?o) (no (ruled-out ?o)))
    (then (choose ?o)))

  (rule the-only-option-left
    (says "When every option but one is ruled out, take the one left.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (when (only-remaining ?o))
    (then (choose ?o))))

```

## Output

One JSON line per conversation, keys in this order:
{"id": "...", "evidence": [...], "unknown": [...], "functions": [...], "facts": [...], "targets": [...],
"gaps": [...], "notes": "..."}

Each line of your input file is {"id": ..., "conversation": "1 persuader: ...\n2 persuadee: ..."}.
