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
- `asks-for`: write only the request still standing at the end of the conversation, the last one the persuadee
  answered. Earlier requests that were replaced are not facts.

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
;; general-v2 · released 2026-09-28 after Norman's review (skill decision-library-update).
;; general-v1 plus candidates A–E from functional-v0.1 pilot 01's recurring gaps: see draft-general-v2-REVIEW.md
;; and CHANGES.md. Every rule carries (elsewhere ...). already-covered now needs (says-covered ...).
;; Extraction writes (asks-for ...) only for the request still standing at the end: the last one the person answered.
(library general-v2
  (constants essentials nothing)

  ;; evidence about the people in the decision (open world: absent means unknown)
  (predicate needed-for 2 person (says "resource ?1 is needed for ?2"))
  (predicate contributes-regularly 2 person (says "?1 already contributes regularly to kind of goal ?2"))
  (predicate values 2 person (says "?1 values goal ?2"))
  (predicate same-situation 2 person (says "?1 is in the same situation as ?2"))
  (predicate takes 2 person (says "?1 takes option ?2"))
  (predicate moves-action-later 2 person (says "?1 moves the action ?2 outside the decision setting"))
  (predicate puts-first 2 person (says "?1 puts ?2 first"))
  ;; draft v2
  (predicate spare-only 2 person (says "?1 has only ?2 free to spend, a part of a larger resource"))
  (predicate none-to-spare 2 person (says "?1 has none of ?2 to spare"))
  (predicate keeps 2 person (says "?1 prefers to keep all of ?2"))
  (predicate says-covered 2 person (says "?1 says their existing contribution covers kind of goal ?2"))
  (predicate has-given-to 2 person (says "?1 has given to kind of goal ?2 before, once or more"))
  (predicate doubts-effect 2 person (says "?1 doubts that option ?2 achieves what it is for"))
  (predicate asks-for 2 person (says "?1 asks for option ?2, as the current request"))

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
  (predicate gave-before 1 derived (says "the person has given to kind of goal ?1 before"))
  (predicate withheld 1 derived (says "?1 is withheld: the person keeps it or has none to spare"))

  (rule essentials-first
    (says "Something needed for essentials is not free to spend on anything else.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (elsewhere "a renter who needs this month’s wages for rent does not treat them as free for a holiday")
    (when (needed-for ?r essentials))
    (then (add (not-free ?r))))

  (rule large-part-is-not-free
    (says "A part of something not free to spend is not free either, unless the part is small.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (elsewhere "a student who needs most of their savings for tuition can still spend a few dollars of it on a book")
    (when (not-free ?r) (part-of ?p ?r) (no (small ?p)))
    (then (add (not-free ?p))))

  (rule cannot-pay
    (says "An option that costs something not free to spend is ruled out.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (elsewhere "a buyer rules out a car that would take money they need for rent")
    (when (option ?o) (costs ?o ?r) (not-free ?r))
    (then (add (ruled-out ?o))))

  (rule already-covered
    (says "Someone who contributes regularly to a kind of goal, and says that covers it, treats a new request for it as covered.")
    (source "illustrative: functional-v0.1 NOTE §3; changed in v2, candidate C")
    (elsewhere "someone who says their monthly gym fee already covers exercise turns down a second fitness class")
    (when (contributes-regularly person ?k) (says-covered person ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (need-met ?g))))

  (rule no-reason-to-pay
    (says "An option whose goal's need is already met is ruled out.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (elsewhere "a job seeker whose need for income is already met by a new offer turns down a second interview")
    (when (option ?o) (serves ?o ?g) (need-met ?g))
    (then (add (ruled-out ?o))))

  (rule moved-outside-the-setting
    (says "An action the person moves outside the decision setting is often not taken.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (elsewhere "a shopper who says they will come back tomorrow to buy it often never returns")
    (when (moves-action-later person ?o))
    (then (add (ruled-out ?o))))

  (rule affordable-if-free
    (says "An option is affordable when what it costs is free to spend.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (elsewhere "a laptop costing only money set aside for spending is affordable to its buyer")
    (when (option ?o) (costs ?o ?r) (no (not-free ?r)))
    (then (add (affordable ?o))))

  (rule reason-from-a-valued-goal
    (says "An option that serves a goal the person values gives them a reason to take it.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (elsewhere "someone who values staying healthy has a reason to join a gym that serves that goal")
    (when (option ?o) (serves ?o ?g) (values person ?v) (kind-of ?g ?v))
    (then (add (has-reason ?o))))

  (rule reason-from-a-peer
    (says "Someone in the same situation taking an option gives the person a reason to take it too.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (elsewhere "a worker whose colleague in the same job joins the union has a reason to join too")
    (when (takes ?p ?o) (same-situation ?p person) (option ?o))
    (then (add (has-reason ?o))))

  (rule take-an-affordable-option-with-a-reason
    (says "Take an option that is affordable, that the person has a reason for, and that is not ruled out.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (elsewhere "a volunteer takes a shift they have a reason for and time to give")
    (when (has-reason ?o) (affordable ?o) (no (ruled-out ?o)))
    (then (choose ?o)))

  (rule the-only-option-left
    (says "When every option but one is ruled out, take the one left.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (elsewhere "when every flight but one is sold out or too expensive, the traveller takes the one left")
    (when (only-remaining ?o))
    (then (choose ?o)))

  ;; ------------------------------------------------------------ v2 candidates
  ;; A. only a part is free (pilot 01: 12036, 15624, 18473)
  (rule only-the-spare-part
    (says "When only a part of a resource is free to spend, the whole of it is not.")
    (source "v2 candidate A: pilot-01 12036, 15624, 18473")
    (elsewhere "a diner who has only twenty dollars of their wallet to spare will not order a sixty-dollar meal")
    (when (spare-only person ?p) (part-of ?p ?r))
    (then (add (not-free ?r))))

  ;; B. none to spare, or keeping it (pilot 01: 12274, 14535, 17383)
  (rule nothing-to-spare
    (says "A resource the person has none of to spare is withheld.")
    (source "v2 candidate B: pilot-01 14535, 17383")
    (elsewhere "someone with no free evenings withholds every evening from a new evening class")
    (when (none-to-spare person ?r))
    (then (add (withheld ?r))))

  (rule keeping-it
    (says "A resource the person prefers to keep is withheld.")
    (source "v2 candidate B: pilot-01 12274, 17383")
    (elsewhere "a collector who prefers to keep a painting withholds it from sale, whatever the offer")
    (when (keeps person ?r))
    (then (add (withheld ?r))))

  (rule withheld-is-not-free
    (says "A withheld resource is not free to spend.")
    (source "v2 candidate B")
    (elsewhere "a car its owner will not lend is not available for a friend's move")
    (when (withheld ?r))
    (then (add (not-free ?r))))

  (rule withheld-parts-too
    (says "No part of a withheld resource is free to spend, however small.")
    (source "v2 candidate B")
    (elsewhere "someone keeping all of their savings will not spend even a small part of them")
    (when (withheld ?r) (part-of ?p ?r))
    (then (add (not-free ?p))))

  ;; C. past giving as a reason to give again (pilot 01: 6831, 9226, 10246, 12522, 17018, 19330, 19962)
  (rule a-past-gift-is-giving-before
    (says "Having given to a kind of goal once is having given to it before.")
    (source "v2 candidate C: pilot-01 6831, 19330")
    (elsewhere "someone who donated blood once has given blood before")
    (when (has-given-to person ?k))
    (then (add (gave-before ?k))))

  (rule regular-giving-is-giving-before
    (says "Contributing regularly to a kind of goal is having given to it before.")
    (source "v2 candidate C: pilot-01 9226, 10246, 12522, 17018, 19962")
    (elsewhere "a monthly blood donor has given blood before")
    (when (contributes-regularly person ?k))
    (then (add (gave-before ?k))))

  (rule reason-from-giving-before
    (says "Having given to a kind of goal before gives a reason to take an option serving it, unless the person says that giving already covers it.")
    (source "v2 candidate C")
    (elsewhere "someone who has volunteered at a food bank has a reason to sign up for its next drive")
    (when (gave-before ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k) (no (need-met ?g)))
    (then (add (has-reason ?o))))

  ;; D. doubt that the option achieves its goal (pilot 01: 5987, 8880, 14149, 18852)
  (rule doubted-options-are-ruled-out
    (says "An option the person doubts will achieve what it is for is ruled out.")
    (source "v2 candidate D: pilot-01 5987, 8880, 14149, 18852")
    (elsewhere "a patient who doubts a treatment works turns it down")
    (when (doubts-effect person ?o))
    (then (add (ruled-out ?o))))

  ;; E. the current request as a reason (pilot 01: 12274, 14149, 15624, 17018, 18473, 19962)
  (rule reason-from-a-request
    (says "Someone present asking for an option gives the person a reason to take it.")
    (source "v2 candidate E: pilot-01 12274, 14149, 15624, 17018, 18473, 19962")
    (elsewhere "a neighbour asked to water plants for a week has a reason to agree")
    (when (asks-for ?p ?o) (option ?o))
    (then (add (has-reason ?o))))
)

```

## Output

One JSON line per conversation, keys in this order:
{"id": "...", "evidence": [...], "unknown": [...], "functions": [...], "facts": [...], "targets": [...],
"gaps": [...], "notes": "..."}

Each line of your input file is {"id": ..., "conversation": "1 persuader: ...\n2 persuadee: ..."}.
