# Phase 2: case knowledge for one decision (functional-v0.2)

In an online study, a "persuader" asks a "persuadee" to donate part of their $2 task payment to the charity Save the
Children. You do not know what the persuadee finally did. You receive each conversation with its phase-1 record
(evidence items and functions, written by someone who had not seen the library). **Do not change, add or remove
evidence items or functions.**

## What is already given (universal, not yours to write)

Rules (global), domain knowledge, and this scenario's options and world facts are universal at their level: none
of it is unique to one person or one time. You never write any of it. The scenario:

```racket
;; pfg-donation-v2 · scenario layer (functional-v0.2) · 2026-09-29
;; Universal within one scenario: the PersuasionForGood task, where a persuadee may give part of a $2 task payment to
;; Save the Children. It is shared by every person in the scenario, and holds for no other.
(library pfg-donation-v2
  (extends giving-v2)
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (fact (part-of small-part task-pay) (source "scenario: a small gift is a part of the task payment"))
  (fact (small small-part) (source "scenario: that part is small"))
  (fact (part-of task-pay money) (source "scenario: the task payment becomes part of the person's money")))

```

## What you write: case knowledge, in categories

Every fact about the person uses a **person** predicate, and belongs to that predicate's category.

| Category | What it is | Test |
|---|---|---|
| event | something that happened; it cannot change | could it be dated in the past, and would a later sentence only add to it? |
| state | holds now, and can change | does "…still?" make sense? |
| belief | what the person takes to be true | could it be right or wrong about the world? |
| preference | ranks options or features; flexible. **Wants and feelings are preferences** ("I don't want to donate", "that is so sad") | a want, a feeling, or "I'd rather…"? |
| habit | a regular pattern of the person's own acts ("I seldom give", "every year I give to…") | a frequency word, or "stopped/started X-ing"? |
| bias | a systematic tendency in how the person evaluates | would it apply to any choice? usually a hypothesis |

**"facts"**: `{"atom": "(needed-for task-pay essentials)", "category": "state", "function": "F2", "evidence": "E6",
"hypothesis": null, "alternative": null}`
- Use `person` for the persuadee and `persuader` for the persuader. Use the scenario's names (`task-pay`,
  `small-part`, `money`, the option names).
- Each fact cites the ONE phase-1 evidence item whose exact words state it. Write only what the words state.
- Each sentence stands on its own. Write the state at the end of the conversation.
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

- **"targets"** (the choice): a committed declaration of what the person does: "I'll give $1", "No, thank you",
  "for today it would be $0". `{"option": "donate-all" | "donate-a-little" | "give-nothing" | "donate", "evidence":
  "E9"}`. `donate` means a committed gift with no amount. Questions ("Is $2 ok?"), interest, conditions, wants
  ("I don't want to") and the means of payment are **not** statements. They are facts.
- **"statements"** (approval): the person's approval of **this** option or recipient: "they do great work", "yes, go
  ahead". `{"atom": "(approves person helping-children-abroad)", "evidence": "E4"}`. Write it about the option's
  goal (`helping-children-abroad`) or about an option. A remark about the person's own giving elsewhere is a habit or
  preference, not an approval.

A statement is never also written as a fact.

## Gaps and carried

- `{"function": "F3", "kind": "predicate" | "rule", "note": "..."}`: no person predicate can state it, or no rule
  reads its facts toward what the function favours.
- `{"function": "F1", "by": "end-state" | "task", "note": "..."}` in "carried": settled by the end of the
  conversation, or already stated by the scenario.
- Every function has facts, a gap, or a "carried" entry.

## The person predicates, by category

**event**
- `(takes ...)` [2]: ?1 takes option ?2
- `(has-given-to ...)` [2]: ?1 has given to kind of goal ?2 before, once or more
- `(asks-for ...)` [2]: ?1 asks for option ?2, as the current request
- `(asks-for-some ...)` [2]: ?1 asks the person to take some option serving goal ?2, without naming which
- `(offers-to-match ...)` [1]: ?1 offers to add as much as the person gives
- `(asks-about ...)` [2]: ?1 asks about ?2 before deciding
- `(gave-example ...)` [2]: ?1, someone other than the decision-maker, has given to kind of goal ?2
- `(leaves-undecided ...)` [1]: ?1 leaves the decision without stating a choice
- `(names-amount ...)` [2]: ?1 names amount ?2, which none of the options is

**state**
- `(needed-for ...)` [2]: resource ?1 is needed for ?2
- `(same-situation ...)` [2]: ?1 is in the same situation as ?2
- `(spare-only ...)` [2]: ?1 has only ?2 free to spend, a part of a larger resource
- `(none-to-spare ...)` [2]: ?1 has none of ?2 to spare
- `(committed-elsewhere ...)` [2]: ?1 has already committed part of ?2 to other uses
- `(means-limited ...)` [2]: ?1 has limited means in ?2: not all of it is free, though a little may be
- `(rapport-with ...)` [2]: ?1 has friendly rapport with ?2

**belief**
- `(says-covered ...)` [2]: ?1 says their existing contribution covers kind of goal ?2
- `(doubts-effect ...)` [2]: ?1 doubts that option ?2 achieves what it is for
- `(small-is-enough ...)` [2]: ?1 believes a small amount achieves goal ?2
- `(believes-effective ...)` [2]: ?1 believes option ?2 achieves what it is for
- `(takes-task-as ...)` [2]: ?1 takes the task to be ?2, not the decision posed
- `(distrusts ...)` [2]: ?1 distrusts recipients of kind ?2 (for example non-profits in general)

**preference**
- `(values ...)` [2]: ?1 values goal ?2
- `(moves-action-later ...)` [2]: ?1 moves the action ?2 outside the decision setting
- `(puts-first ...)` [2]: ?1 puts ?2 first
- `(keeps ...)` [2]: ?1 prefers to keep all of ?2
- `(considers ...)` [2]: ?1 is considering option ?2, not yet committed to it
- `(worries-too-little ...)` [2]: ?1 worries that option ?2 is not enough
- `(interested-in ...)` [2]: ?1 is interested in taking some option serving goal ?2
- `(pays-by ...)` [2]: ?1 would pay by means ?2
- `(moved-by-need ...)` [2]: ?1 is moved by the need behind kind of goal ?2
- `(requires ...)` [2]: ?1 takes an option only if what it serves has property ?2
- `(rejects ...)` [2]: ?1 rejects what ?2 offered: a claim, a reason, a source, or the request
- `(feels-duty ...)` [2]: ?1 feels a duty to help toward kind of goal ?2

**habit**
- `(contributes-regularly ...)` [2]: ?1 already contributes regularly to kind of goal ?2
- `(seldom-gives ...)` [2]: ?1 seldom gives toward kind of goal ?2
- `(holds-choice ...)` [1]: ?1 holds to a choice already stated when asked again

Statements (never facts): `(approves ...)` [2]: ?1 approves of ?2: a statement, which constrains chains and is never read by a rule

## The rules (for reference)

```racket
;; general-v9 (functional-v0.2) · 2026-09-29 · global layer · released under standing instruction; review pending
;; general-v8 with conflicts narrowed to the same object, and W (distrusted-recipients, belief `distrusts`), from
;; functional-v0.2 pilot 01 (design/functional-v0.2/DESIGN.md §10).
(library general-v9
  (constants essentials nothing)

  ;; evidence about the people in the decision (open world: absent means unknown)
  (predicate needed-for 2 person (category state) (says "resource ?1 is needed for ?2"))
  (predicate contributes-regularly 2 person (category habit) (says "?1 already contributes regularly to kind of goal ?2"))
  (predicate values 2 person (category preference) (says "?1 values goal ?2"))
  (predicate same-situation 2 person (category state) (says "?1 is in the same situation as ?2"))
  (predicate takes 2 person (category event) (says "?1 takes option ?2"))
  (predicate moves-action-later 2 person (category preference) (says "?1 moves the action ?2 outside the decision setting"))
  (predicate puts-first 2 person (category preference) (says "?1 puts ?2 first"))
  ;; v2
  (predicate spare-only 2 person (category state) (says "?1 has only ?2 free to spend, a part of a larger resource"))
  (predicate none-to-spare 2 person (category state) (says "?1 has none of ?2 to spare"))
  (predicate keeps 2 person (category preference) (says "?1 prefers to keep all of ?2"))
  (predicate says-covered 2 person (category belief) (says "?1 says their existing contribution covers kind of goal ?2"))
  (predicate has-given-to 2 person (category event) (says "?1 has given to kind of goal ?2 before, once or more"))
  (predicate doubts-effect 2 person (category belief) (says "?1 doubts that option ?2 achieves what it is for"))
  (predicate asks-for 2 person (category event) (says "?1 asks for option ?2, as the current request"))
  ;; v3
  (predicate small-is-enough 2 person (category belief) (says "?1 believes a small amount achieves goal ?2"))
  (predicate believes-effective 2 person (category belief) (says "?1 believes option ?2 achieves what it is for"))
  (predicate asks-for-some 2 person (category event) (says "?1 asks the person to take some option serving goal ?2, without naming which"))
  (predicate offers-to-match 1 person (category event) (says "?1 offers to add as much as the person gives"))
  (predicate committed-elsewhere 2 person (category state) (says "?1 has already committed part of ?2 to other uses"))
  ;; v4: facts and preferences no rule reads yet
  (predicate considers 2 person (category preference) (says "?1 is considering option ?2, not yet committed to it"))
  (predicate worries-too-little 2 person (category preference) (says "?1 worries that option ?2 is not enough"))
  (predicate interested-in 2 person (category preference) (says "?1 is interested in taking some option serving goal ?2"))
  (predicate asks-about 2 person (category event) (says "?1 asks about ?2 before deciding"))
  (predicate pays-by 2 person (category preference) (says "?1 would pay by means ?2"))
  ;; v5
  (predicate gave-example 2 person (category event) (says "?1, someone other than the decision-maker, has given to kind of goal ?2"))
  (predicate moved-by-need 2 person (category preference) (says "?1 is moved by the need behind kind of goal ?2"))
  (predicate requires 2 person (category preference) (says "?1 takes an option only if what it serves has property ?2"))
  (predicate has-property 2 world (says "goal ?1 has property ?2"))
  (predicate rejects 2 person (category preference) (says "?1 rejects what ?2 offered: a claim, a reason, a source, or the request"))
  (predicate leaves-undecided 1 person (category event) (says "?1 leaves the decision without stating a choice"))
  (predicate takes-task-as 2 person (category belief) (says "?1 takes the task to be ?2, not the decision posed"))
  (predicate names-amount 2 person (category event) (says "?1 names amount ?2, which none of the options is"))
  (predicate approves 2 statement (says "?1 approves of ?2: a statement, which constrains chains and is never read by a rule"))
  ;; v8: what contradicts an approval. A chain that rests on it fails.
  (conflicts (approves person ?x) (doubts-effect person ?x))
  (conflicts (approves person ?x) (rejects person ?x))
  ;; v9: an approval conflicts only with doubting or rejecting the same thing. Approving a cause while distrusting
  ;; the organisations that serve it is consistent (functional-v0.2 pilot 01, 10991).
  ;; v7
  (predicate means-limited 2 person (category state) (says "?1 has limited means in ?2: not all of it is free, though a little may be"))
  (predicate feels-duty 2 person (category preference) (says "?1 feels a duty to help toward kind of goal ?2"))
  (predicate seldom-gives 2 person (category habit) (says "?1 seldom gives toward kind of goal ?2"))
  (predicate rapport-with 2 person (category state) (says "?1 has friendly rapport with ?2"))
  (predicate distrusts 2 person (category belief) (says "?1 distrusts recipients of kind ?2 (for example non-profits in general)"))
  (predicate holds-choice 1 person (category habit) (says "?1 holds to a choice already stated when asked again"))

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


  ;; ------------------------------------------------------------ v3 candidates
  ;; F. a small amount is enough (4385, 6831; 3731, 13245, 18621, 19016)
  (rule larger-not-needed
    (says "When a person believes a small amount achieves a goal, an option costing the whole, of which that small amount is a part, is not needed and is ruled out.")
    (source "v3 candidate F: pilot-01 4385, 6831; pilot-02 3731, 13245, 18621, 19016")
    (elsewhere "someone who believes one coat of paint covers the wall does not buy a second can")
    (when (small-is-enough person ?v) (option ?o) (serves ?o ?g) (kind-of ?g ?v) (costs ?o ?r)
          (option ?s) (serves ?s ?g) (costs ?s ?p) (part-of ?p ?r) (small ?p))
    (then (add (ruled-out ?o))))

  ;; G. trust that the option works (4385; 16790, 17322, 17738, 18764, 19016)
  (rule reason-from-trust
    (says "Believing an option achieves what it is for gives a reason to take it.")
    (source "v3 candidate G: pilot-01 4385; pilot-02 16790, 17322, 17738, 18764, 19016")
    (elsewhere "a patient who believes a treatment works has a reason to take it")
    (when (believes-effective person ?o) (option ?o))
    (then (add (has-reason ?o))))

  ;; H. a request that names no option (8880, 9226, 19962; 15475, 16790)
  (rule reason-from-an-open-request
    (says "Someone present asking the person to do something for a goal, without saying how much, gives a reason to take any option serving it.")
    (source "v3 candidate H: pilot-01 8880, 9226, 19962; pilot-02 15475, 16790")
    (elsewhere "a colleague asking for help with a move, without saying for how long, gives a reason to offer any amount of help")
    (when (asks-for-some ?p ?v) (option ?o) (serves ?o ?g) (kind-of ?g ?v))
    (then (add (has-reason ?o))))

  ;; I. an offer to match the gift (12522; 8094, 17655, 18642)
  (rule reason-from-a-match
    (says "Someone offering to add as much as the person gives makes each option serving a goal worth more, which gives a reason to take it.")
    (source "v3 candidate I: pilot-01 12522; pilot-02 8094, 17655, 18642")
    (elsewhere "an employee whose employer matches retirement savings has a reason to save")
    (when (offers-to-match ?p) (option ?o) (serves ?o ?g))
    (then (add (has-reason ?o))))

  ;; J. part of the resource committed elsewhere (17018; 6281, 17322, 18621)
  (rule partly-committed
    (says "When part of a resource is already committed to other uses, the whole of it is not free to spend; a small part may still be.")
    (source "v3 candidate J: pilot-01 17018; pilot-02 6281, 17322, 18621")
    (elsewhere "someone whose paycheck is partly committed to a loan will not spend all of it on a holiday")
    (when (committed-elsewhere person ?r))
    (then (add (not-free ?r))))



  ;; ------------------------------------------------------------ v5 candidates
  ;; L. someone else's gift as an example (8820, 19821, 20670, 20630; earlier 8880, 19330)
  (rule reason-from-an-example
    (says "Someone else having given to a kind of goal gives the person a reason to take an option serving it.")
    (source "v5 candidate L: pilot-03 8820, 19821, 20670; pilot-02 20630")
    (elsewhere "a neighbour who hears that others on the street planted trees has a reason to plant one")
    (when (gave-example ?p ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (has-reason ?o))))

  ;; M. moved by the need (3731, 6281, 8820, 18143, 20630, 15475)
  (rule reason-from-need
    (says "Being moved by the need behind a kind of goal gives a reason to take an option serving it.")
    (source "v5 candidate M: pilot-02 3731, 6281, 15475, 20630; pilot-03 8820, 18143")
    (elsewhere "someone moved by a friend's struggle to move house has a reason to offer help")
    (when (moved-by-need person ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (has-reason ?o))))

  ;; R. a requirement the option's goal does not meet (5886, 5278, 18621)
  (rule unmet-requirement
    (says "An option serving a goal that lacks a property the person requires is ruled out.")
    (source "v5 candidate R: pilot-03 5886, 5278; pilot-02 18621")
    (elsewhere "a shopper who buys only locally made goods rules out an imported chair")
    (when (requires person ?q) (option ?o) (serves ?o ?g) (no (has-property ?g ?q)))
    (then (add (ruled-out ?o))))


  ;; ------------------------------------------------------------ v6 (Milestone 1, round 1)
  ;; S. interest in helping a kind of goal (pilot-04 11974, 18392; also 9730, 13392, 14433, 17221)
  (rule reason-from-interest
    (says "Being interested in taking some option serving a kind of goal gives a reason to take one.")
    (source "v6 candidate S: pilot-04 11974, 18392, 9730, 14433; pilot-05 13392; pilot-03 17221")
    (elsewhere "someone interested in learning an instrument has a reason to sign up for a first lesson")
    (when (interested-in person ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (has-reason ?o))))

  ;; T. withholding a whole withholds its parts at every depth (pilot-04 9730; earlier 14535, 10246, 4650)
  (rule withheld-reaches-parts
    (says "Every part of a withheld resource is withheld too, however deep.")
    (source "v6 candidate T: pilot-04 9730; pilot-01 14535, 10246, 4650")
    (elsewhere "a household keeping all of its savings keeps each account those savings are held in")
    (when (withheld ?r) (part-of ?p ?r))
    (then (add (withheld ?p))))


  ;; ------------------------------------------------------------ v7 (Milestone 1, round 2)
  ;; U. limited means (19740, 8489, 10534, 17425, 17201, 20892)
  (rule limited-means
    (says "When a person's means are limited, the whole of the resource is not free to spend; a small part may still be.")
    (source "v7 candidate U: pilot-06 19740, 20892; pilot-07 8489, 10534, 17425, 17201")
    (elsewhere "someone between jobs will not spend their whole savings on a holiday, though a small treat may be fine")
    (when (means-limited person ?r))
    (then (add (not-free ?r))))

  ;; V. a felt duty to help (10534, 8840, 20363)
  (rule reason-from-duty
    (says "Feeling a duty to help toward a kind of goal gives a reason to take an option serving it.")
    (source "v7 candidate V: pilot-07 10534, 8840; pilot-06 20363")
    (elsewhere "a neighbour who feels a duty to help after a storm has a reason to join the clean-up")
    (when (feels-duty person ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (has-reason ?o))))


  ;; ------------------------------------------------------------ v9
  ;; W. distrust of a kind of recipient (Milestone 1 round 3: 14810, 15041, 8960; functional-v0.2 pilot 01: 10991)
  (rule distrusted-recipients
    (says "An option serving a goal of a kind of recipient the person distrusts is ruled out.")
    (source "v9 candidate W: pilot-09 14810, 15041; pilot-08 8960; v0.2 pilot-01 10991")
    (elsewhere "a buyer who distrusts used-car dealers rules out every car from a dealer lot")
    (when (distrusts person ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (ruled-out ?o))))
)

```

## Output

One JSON line per conversation: {"id": "...", "facts": [...], "targets": [...], "statements": [...], "gaps": [...],
"carried": [...], "notes": "..."}. Match inputs by "id"; if an id appears twice in the phase-1 file, use the last.
