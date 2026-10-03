# Step 4: the observation store for one decision (functional-v0.6; agent decision-case-knowledge)

In an online study, a "persuader" asks a "persuadee" to donate part of their $2 task payment to the charity Save the
Children. You do not know what the persuadee finally did. You receive each conversation with its evidence matrix (step 2) and functional specification (step 3)
(both written by agents that had not seen the library). **Do not change, add or remove
evidence items or functions.**

## What is already given (universal, not yours to write)

Rules (global), domain knowledge, and this scenario's options and world facts are universal at their level: none
of it is unique to one person or one time. You never write any of it. The scenario:

```racket
;; rules-v1 · functional-v0.6 · the starting rule library (2026-10-02)
;; v0.5's general-v11 rules, unchanged: limits, wants, what the person will not take, the choice. Its person predicates
;; are declared in observations-v1, which this layer extends. Discovered concepts and rules go in discovered-v1.
(library rules-v1
  (extends observations-v1)
  (constants essentials nothing)

  ;; evidence about the people in the decision (open world: absent means unknown)
  ;; v2
  ;; v3
  ;; v4: facts and preferences no rule reads yet
  ;; v5
  (predicate has-property 2 world (args goal property) (says "goal ?1 has property ?2"))
  ;; v13: a doubt about this recipient or gift is a judgment, a statement (Norman, 2026-09-30)
  (conflicts (doubts person ?x) (believes-effective person ?x))
  ;; v8: what contradicts an approval. A chain that rests on it fails.
  (conflicts (approves person ?x) (doubts-effect person ?x))
  (conflicts (approves person ?x) (rejects person ?x))
  ;; v9: an approval conflicts only with doubting or rejecting the same thing. Approving a cause while distrusting
  ;; the organisations that serve it is consistent (functional-v0.2 pilot 01, 10991).
  ;; v7
  ;; v12
  ;; 2026-09-30: the reason 11953 gave ("Maybe you are getting something if I donate, but no")
  (predicate serves-what-comes-first 1 derived (args option) (says "option ?1 serves a kind of goal the person puts first"))

  ;; the options and general knowledge (closed world)
  (predicate costs 2 world (args option resource) (says "option ?1 costs ?2"))
  (predicate serves 2 world (args option goal) (says "option ?1 serves goal ?2"))
  (predicate part-of 2 world (args resource resource) (says "?1 is a part of ?2"))
  (predicate small 1 world (args resource) (says "?1 is small"))

  ;; only rules conclude these (closed world)
  (predicate not-free 1 derived (args resource) (says "?1 is not free to spend"))
  (predicate ruled-out 1 derived (args option) (says "option ?1 is ruled out: the person cannot pay for it"))
  (predicate need-met 1 derived (args goal) (says "the need behind goal ?1 is already met"))
  (predicate affordable 1 derived (args option) (says "option ?1 costs only what is free to spend"))
  ;; v11: conclusions say what they mean; there is no reason-for / reason-against layer
  (predicate wants-served 1 derived (args goal) (says "the person wants goal ?1 served"))
  (predicate will-not-take 1 derived (args option) (says "the person will not take option ?1 now"))
  (predicate kept 1 derived (args resource) (says "?1 is something the person prefers to keep"))
  (predicate serves-a-want 1 derived (args option) (says "option ?1 serves a goal the person wants served"))
  (predicate believed-to-work 1 derived (args option) (says "the person believes option ?1 achieves what it is for"))
  (predicate would-be-matched 1 derived (args option) (says "someone would add as much as the person gives through option ?1"))
  (predicate others-give-to 1 derived (args option) (says "others are known to give to what option ?1 serves"))
  (predicate asked-for 1 derived (args option) (says "someone present asked for option ?1 by name"))
  (predicate a-peer-takes 1 derived (args option) (says "someone in the person's situation takes option ?1"))
  (predicate gave-before 1 derived (args goal) (says "the person has given to kind of goal ?1 before"))
  (predicate withheld 1 derived (args resource) (says "?1 is withheld: the person has none of it to spare"))

;; ================================================================ v11: chains of content, and they may compete
;; Norman, 2026-09-29: "There should not use anything like 'reason for', or 'reason against'. Claude should extract
;; different kinds of facts/beliefs/preferences, then the program will search a logical chain."
;; Each rule concludes something with content: what the person can pay, what goal they want served, what they will
;; not take. A chain to a gift and a chain to giving nothing may both hold; the statement settles between them, and
;; then Claude, who records why. No rule here weighs one against the other.

  ;; ---------------------------------------------------------------- what the person can pay (states)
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

  (rule only-the-spare-part
    (says "When only a part of a resource is free to spend, the whole of it is not.")
    (source "v2 candidate A: pilot-01 12036, 15624, 18473")
    (elsewhere "a diner who has only twenty dollars of their wallet to spare will not order a sixty-dollar meal")
    (when (spare-only person ?p) (part-of ?p ?r))
    (then (add (not-free ?r))))

  (rule partly-committed
    (says "When part of a resource is already committed to other uses, the whole of it is not free to spend; a small part may still be.")
    (source "v3 candidate J: pilot-01 17018; pilot-02 6281, 17322, 18621")
    (elsewhere "someone whose paycheck is partly committed to a loan will not spend all of it on a holiday")
    (when (committed-elsewhere person ?r))
    (then (add (not-free ?r))))

  (rule limited-means
    (says "When a person's means are limited, the whole of the resource is not free to spend; a small part may still be.")
    (source "v7 candidate U: pilot-06 19740, 20892; pilot-07 8489, 10534, 17425, 17201")
    (elsewhere "someone between jobs will not spend their whole savings on a holiday, though a small treat may be fine")
    (when (means-limited person ?r))
    (then (add (not-free ?r))))

  (rule nothing-to-spare
    (says "A resource the person has none of to spare is withheld.")
    (source "v2 candidate B: pilot-01 14535, 17383")
    (elsewhere "someone with no free evenings withholds every evening from a new evening class")
    (when (none-to-spare person ?r))
    (then (add (withheld ?r))))

  (rule withheld-reaches-parts
    (says "Every part of a withheld resource is withheld too, however deep.")
    (source "v6 candidate T: pilot-04 9730; pilot-01 14535, 10246, 4650")
    (elsewhere "a household with no savings to spare has none to spare in any account")
    (when (withheld ?r) (part-of ?p ?r))
    (then (add (withheld ?p))))

  (rule withheld-is-not-free
    (says "A withheld resource is not free to spend.")
    (source "v2 candidate B")
    (elsewhere "a car its owner cannot do without is not available for a friend's move")
    (when (withheld ?r))
    (then (add (not-free ?r))))

  (rule cannot-pay
    (says "An option that costs something not free to spend is ruled out.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (elsewhere "a buyer rules out a car that would take money they need for rent")
    (when (option ?o) (costs ?o ?r) (not-free ?r))
    (then (add (ruled-out ?o))))

  (rule affordable-if-free
    (says "An option is affordable when what it costs is free to spend.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (elsewhere "a laptop costing only money set aside for spending is affordable to its buyer")
    (when (option ?o) (costs ?o ?r) (no (not-free ?r)))
    (then (add (affordable ?o))))

  ;; ---------------------------------------------------------------- what goal the person wants served
  (rule wants-what-they-value
    (says "A person who values a kind of goal wants a goal of that kind served.")
    (source "illustrative: functional-v0.1 NOTE §3 (as reason-from-a-valued-goal)")
    (elsewhere "someone who values staying healthy wants their health looked after")
    (when (values person ?v) (option ?o) (serves ?o ?g) (kind-of ?g ?v))
    (then (add (wants-served ?g))))
  (rule wants-the-need-met
    (says "A person moved by the need behind a kind of goal wants a goal of that kind served.")
    (source "v5 candidate M (as reason-from-need)")
    (elsewhere "someone moved by a friend’s struggle wants the friend helped")
    (when (moved-by-need person ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (wants-served ?g))))
  (rule wants-what-they-feel-bound-to
    (says "A person who feels a duty toward a kind of goal wants a goal of that kind served.")
    (source "v7 candidate V (as reason-from-duty)")
    (elsewhere "a neighbour who feels a duty after a storm wants the street cleared")
    (when (feels-duty person ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (wants-served ?g))))
  (rule wants-what-they-are-interested-in
    (says "A person interested in taking some option serving a kind of goal wants a goal of that kind served.")
    (source "v6 candidate S (as reason-from-interest)")
    (elsewhere "someone interested in learning an instrument wants to learn one")
    (when (interested-in person ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (wants-served ?g))))
  (rule a-past-gift-is-giving-before
    (says "Having given to a kind of goal once is having given to it before.")
    (source "v2 candidate C")
    (elsewhere "someone who donated blood once has given blood before")
    (when (has-given-to person ?k))
    (then (add (gave-before ?k))))
  (rule regular-giving-is-giving-before
    (says "Contributing regularly to a kind of goal is having given to it before.")
    (source "v2 candidate C")
    (elsewhere "a monthly blood donor has given blood before")
    (when (contributes-regularly person ?k))
    (then (add (gave-before ?k))))
  (rule wants-what-they-gave-to
    (says "A person who has given to a kind of goal before wants a goal of that kind served, unless they say that giving already covers it.")
    (source "v2 candidate C (as reason-from-giving-before)")
    (elsewhere "someone who has volunteered at a food bank wants the hungry fed")
    (when (gave-before ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k) (no (need-met ?g)))
    (then (add (wants-served ?g))))
  ;; ---------------------------------------------------------------- what the person will not take (beliefs, preferences)
  (rule keeping-it
    (says "A resource the person prefers to keep is kept.")
    (source "v2 candidate B, a preference since v10")
    (elsewhere "a collector who prefers to keep their paintings keeps each one")
    (when (keeps person ?r))
    (then (add (kept ?r))))
  (rule kept-reaches-parts
    (says "Every part of a kept resource is kept too.")
    (source "v10")
    (elsewhere "someone who prefers to keep their savings keeps each account")
    (when (kept ?r) (part-of ?p ?r))
    (then (add (kept ?p))))
  (rule not-spending-what-one-keeps
    (says "A person will not take an option that costs something they prefer to keep.")
    (source "v10 spending-what-one-keeps")
    (elsewhere "a saver who prefers to keep their savings will not spend them on a holiday")
    (when (option ?o) (costs ?o ?r) (kept ?r))
    (then (add (will-not-take ?o))))
  (rule not-now
    (says "A person who moves an action outside the decision setting will not take it now.")
    (source "illustrative: functional-v0.1 NOTE §3 (as moved-outside-the-setting)")
    (elsewhere "a shopper who says they will come back tomorrow does not buy today")
    (when (moves-action-later person ?o))
    (then (add (will-not-take ?o))))
  (rule not-what-does-not-work
    (says "A person will not take an option they doubt achieves what it is for.")
    (source "v2 candidate D")
    (elsewhere "a patient who doubts a treatment works turns it down")
    (when (doubts-effect person ?o))
    (then (add (will-not-take ?o))))
  (rule not-without-what-they-require
    (says "A person will not take an option serving a goal that lacks a property they require.")
    (source "v5 candidate R")
    (elsewhere "a shopper who buys only locally made goods will not buy an imported chair")
    (when (requires person ?q) (option ?o) (serves ?o ?g) (no (has-property ?g ?q)))
    (then (add (will-not-take ?o))))
  (rule not-from-whom-they-distrust
    (says "A person will not take an option serving a kind of recipient they distrust.")
    (source "v9 candidate W")
    (elsewhere "a buyer who distrusts used-car dealers will not buy from a dealer lot")
    (when (distrusts person ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (will-not-take ?o))))
  (rule already-covered
    (says "Someone who contributes regularly to a kind of goal, and says that covers it, treats the need as met.")
    (source "illustrative: functional-v0.1 NOTE §3; v2 candidate C")
    (elsewhere "someone who says their gym fee covers exercise treats exercise as covered")
    (when (contributes-regularly person ?k) (says-covered person ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (need-met ?g))))
  (rule not-for-a-met-need
    (says "A person will not take an option whose goal they treat as already met.")
    (source "illustrative: functional-v0.1 NOTE §3 (as no-reason-to-pay)")
    (elsewhere "a job seeker with an offer in hand skips a second interview")
    (when (option ?o) (serves ?o ?g) (need-met ?g))
    (then (add (will-not-take ?o))))
  (rule not-more-than-enough
    (says "When a person believes a small amount achieves a goal, they will not take the option costing the whole, of which that small amount is a part.")
    (source "v3 candidate F")
    (elsewhere "someone who believes one coat of paint covers the wall does not buy a second can")
    (when (small-is-enough person ?v) (option ?o) (serves ?o ?g) (kind-of ?g ?v) (costs ?o ?r) (option ?s) (serves ?s ?g) (costs ?s ?p) (part-of ?p ?r) (small ?p))
    (then (add (will-not-take ?o))))
  (rule not-what-one-cannot-pay
    (says "A person will not take an option they cannot pay for.")
    (source "v11")
    (elsewhere "someone who cannot afford a car does not buy it")
    (when (ruled-out ?o))
    (then (add (will-not-take ?o))))
  ;; 2026-09-30: rules that read items extraction was already writing but no rule read (Norman: "anything in the
  ;; program should be usable by chains")
  (rule what-comes-first
    (says "An option serving a goal of a kind the person puts first serves what comes first for them.")
    (source "2026-09-30: puts-first was written (\"I'd rather donate locally\") but no rule read it")
    (elsewhere "for someone who puts family first, a family holiday serves what comes first")
    (when (puts-first person ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (serves-what-comes-first ?o))))

  (rule not-what-comes-second
    (says "A person who puts one kind of goal first will not take an option that serves another kind instead.")
    (source "2026-09-30: 14596 \"I'd rather donate locally\", 15308; 16955 \"right here in the United States\"")
    (elsewhere "a buyer who puts local produce first will not buy the imported brand")
    (when (puts-first person ?k) (option ?o) (serves ?o ?g) (no (serves-what-comes-first ?o)))
    (then (add (will-not-take ?o))))

  (rule not-what-they-stopped
    (says "A person who has stopped giving to a kind of goal will not take an option serving it now.")
    (source "2026-09-30: 18704 \"I cancelled it at the moment since I just had a baby\"")
    (elsewhere "someone who has cancelled a gym membership does not sign up for a class there this week")
    (when (stopped-giving person ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (will-not-take ?o))))

  (rule not-for-one-who-gains
    (says "A person who suspects the one asking gains from the gift will not take what is asked.")
    (source "2026-09-30: 11953 \"Maybe you are getting something if I donate, but no\"")
    (elsewhere "a customer who suspects the salesperson earns a commission on the upgrade declines the upgrade")
    (when (suspects-gain person ?p) (asks-for-some ?p ?g) (option ?o) (serves ?o ?g))
    (then (add (will-not-take ?o))))

  ;; ---------------------------------------------------------------- what the options are to the person
  (rule what-serves-a-want
    (says "An option serving a goal the person wants served serves a want of theirs.")
    (source "v11")
    (elsewhere "a gym near home serves a person who wants to be fit")
    (when (wants-served ?g) (option ?o) (serves ?o ?g))
    (then (add (serves-a-want ?o))))
  (rule what-they-believe-works
    (says "An option the person believes achieves what it is for is believed to work.")
    (source "v3 candidate G (as reason-from-trust)")
    (elsewhere "a patient who says a treatment works believes it works")
    (when (believes-effective person ?o) (option ?o))
    (then (add (believed-to-work ?o))))
  (rule a-match-on-offer
    (says "When someone offers to add as much as the person gives, each option serving a goal would be matched.")
    (source "v3 candidate I (as reason-from-a-match)")
    (elsewhere "an employer matching pension savings matches each contribution")
    (when (offers-to-match ?p) (option ?o) (serves ?o ?g))
    (then (add (would-be-matched ?o))))
  (rule others-already-give
    (says "When others are known to give to a kind of goal, they give to what an option serving it serves.")
    (source "v5 candidate L (as reason-from-an-example)")
    (elsewhere "neighbours who planted trees give to a greener street")
    (when (gave-example ?p ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (others-give-to ?o))))
  (rule a-named-request
    (says "Someone present asking for an option by name has asked for it.")
    (source "v2 candidate E (as reason-from-a-request)")
    (elsewhere "a neighbour asked to water plants for a week has been asked for that")
    (when (asks-for ?p ?o) (option ?o))
    (then (add (asked-for ?o))))
  (rule a-peer-choice
    (says "Someone in the same situation taking an option is a peer taking it.")
    (source "illustrative: functional-v0.1 NOTE §3 (as reason-from-a-peer)")
    (elsewhere "a colleague in the same job joining the union is a peer joining")
    (when (takes ?p ?o) (same-situation ?p person) (option ?o))
    (then (add (a-peer-takes ?o))))
  ;; ---------------------------------------------------------------- the choice
  (rule serve-a-wanted-goal
    (says "Take an affordable option that serves a goal the person wants served.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (elsewhere "someone who wants their garden watered, and can, waters it")
    (when (serves-a-want ?o) (affordable ?o) (no (ruled-out ?o)))
    (then (choose ?o)))
  (rule serve-a-wanted-goal-by-what-works
    (says "Take an affordable option that serves a goal the person wants served, and that they believe achieves it.")
    (source "v11: a preference and a belief together (practical syllogism)")
    (elsewhere "someone who wants to be fit, and believes this gym works, joins it")
    (when (serves-a-want ?o) (believed-to-work ?o) (affordable ?o) (no (ruled-out ?o)))
    (then (choose ?o)))
  (rule double-a-wanted-gift
    (says "Take an affordable option serving a wanted goal when someone would match it.")
    (source "v3 candidate I, now needing the want")
    (elsewhere "an employee who wants to save joins the matched pension plan")
    (when (serves-a-want ?o) (would-be-matched ?o) (affordable ?o) (no (ruled-out ?o)))
    (then (choose ?o)))
  (rule join-others-in-a-wanted-goal
    (says "Take an affordable option serving a wanted goal that others are known to give to.")
    (source "v5 candidate L, now needing the want")
    (elsewhere "a neighbour who wants the street greener plants a tree when others on the street have")
    (when (serves-a-want ?o) (others-give-to ?o) (affordable ?o) (no (ruled-out ?o)))
    (then (choose ?o)))
  (rule do-what-is-asked
    (says "Take an affordable option someone present asked for by name.")
    (source "v2 candidate E")
    (elsewhere "a neighbour asked to water plants for a week agrees")
    (when (asked-for ?o) (affordable ?o) (no (ruled-out ?o)))
    (then (choose ?o)))
  (rule do-as-a-peer-does
    (says "Take an affordable option that someone in the same situation takes.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (elsewhere "a worker whose colleague in the same job joins the union joins too")
    (when (a-peer-takes ?o) (affordable ?o) (no (ruled-out ?o)))
    (then (choose ?o)))
  (rule the-one-they-would-take
    (says "When the person will not take any option but one, take that one.")
    (source "v11, replacing the-only-option-left")
    (elsewhere "a traveller who will not take any flight but the last one takes the last one")
    (when (all-others ?o will-not-take))
    (then (choose ?o)))
)


;; giving-v1 · functional-v0.6 · domain layer (from v0.5 giving-v4), extending rules-v1
;; Universal within the domain of giving: not about one person or one time, and not true of every domain.
(library giving-v1
  (extends rules-v1)
  (fact (kind-of helping-children-abroad helping-children) (source "domain: children abroad are children"))
  (fact (kind-of helping-children-abroad charity) (source "domain: a children's charity is a charity"))
  (fact (kind-of helping-children charity) (source "domain: helping children is charitable giving")))


;; pfg-donation-v1 · functional-v0.6 · scenario layer (from v0.5 pfg-donation-v4), extending giving-v1
;; Universal within one scenario: the PersuasionForGood task, where a persuadee may give part of a $2 task payment to
;; Save the Children. It is shared by every person in the scenario, and holds for no other.
(library pfg-donation-v1
  (extends giving-v1)
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (fact (part-of small-part task-pay) (source "scenario: a small gift is a part of the task payment"))
  (fact (small small-part) (source "scenario: that part is small"))
  (fact (part-of task-pay money) (source "scenario: the task payment becomes part of the person's money")))


;; discovered-v1 · functional-v0.6 · concepts and rules accepted from the discovery engine (2026-10-02)
;; Each entry records its scores (explanatory gain, reuse, accuracy, complexity, redundancy) and the decisions that
;; motivated it. Programs use this layer; it extends the scenario.
(library discovered-v1
  (extends pfg-donation-v1)
)

```

## What you write: observations of ten kinds (Norman, 2026-09-30 and 2026-10-02)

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
| goal | what the person is trying to achieve | "I'm trying to keep a roof over my head" (also a state); "I want to help kids" (also a preference) |
| relation | between the person and someone or something | "I help support my own grandchildren" |
| action | what the person does in the conversation | changes the subject, looks the charity up, asks the persuader's amount |

Lists: "events", "states", "beliefs", "preferences", "habits", "biases". Each item: `{"atom": "(needed-for task-pay
essentials)", "function": "F2", "evidence": "E6", "hypothesis": null, "alternative": null, "because": []}`.
- Use `person` for the persuadee and `persuader` for the persuader. Use the scenario's names (`task-pay`,
  `small-part`, `money`, the option names).
- Each fact cites the ONE evidence item whose exact words state it. Write only what the words state.
- Each sentence stands on its own.
- **Write every position where it was said, including those the person later reversed.** The runtime knows each
  item's turn from its evidence. "Maybe, not right now" (turn 10) and then "okay lets do $1" (turn 12) are both
  recorded: the deferral as a preference, the $1 as a statement. Do not drop an earlier position, and do not merge.
- **Record everything the words state about the decision, in the vocabulary below, whether or not a rule reads it.**
  This is the observation store of functional-v0.6 (Norman's architecture, §5): concepts and rules are discovered
  from it, so what no rule reads today is exactly what discovery needs. Write observations, never inferences: "she
  values family more than money" is not written unless it was said.
- If no predicate fits what the words state, propose one in `"new_predicates"`: `{"name": "answered-satisfactorily",
  "arity": 2, "kind": "event", "args": ["agent", "topic"], "says": "?1's question about ?2 was answered and ?1 accepted
  the answer", "evidence": "E9"}`. `args` gives what each argument is: agent, option, goal, resource, property, amount
  or topic. Name it generally, so it can recur in other decisions; never name a person, a charity or this task. Then use
  it in an item. The manager decides whether it enters the vocabulary. "I have that for monthly donation with them but I cancelled it at the moment since I just had
  a baby and trying to save money for my baby" gives `(has-given-to person helping-children-abroad)`,
  `(stopped-giving person helping-children-abroad)` and `(committed-elsewhere person money)`. The baby is the cause, a
  `because` link (below).
- **Keep what is redundant or contradicting,** each at its own turn. People repeat themselves, hedge, and contradict
  themselves; the search ranks the chains, and repetition counts as corroboration. Do not reconcile the words into one
  story.
- **Record the causes the person gives** ("because", "since", "so", "that's why") as `"because": ["(atom)", ...]` on
  the item they explain. Each cause must be an item of its own; `(life-event person new-baby)` may be written only as
  such a cause. Above, the stopped gift has `"because": ["(life-event person new-baby)", "(committed-elsewhere person
  money)"]`.
- **Every evidence item is used or set aside.** Each item of the evidence matrix is cited by an item, a statement or a
  gap, or listed in "set_aside" as `{"evidence": "E19", "why": "thanks, no bearing"}`.
- The persuader's request is an event: `(asks-for persuader OPTION)` when it names an amount (the rules read it);
  `(asks-for-some persuader GOAL)` when it does not, which a rule reads only together with a suspicion that the asker
  gains. Record each request whose words are in the evidence. If no function covers it, cite the function it bears on
  most closely.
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
"statements": {
  "choice":   [{"option": "donate-a-little", "evidence": "E12", "by": "person"},
               {"option": "donate-a-little", "evidence": "E11", "by": "persuader"}],
  "reason":   [{"for": "E20", "atom": "(suspects-gain person persuader)", "evidence": "E20"}],
  "judgment": [{"atom": "(doubts person helping-children-abroad)", "evidence": "E8"}],
  "claim":    [{"atom": "(contributes-regularly person helping-children)", "by": "person", "evidence": "E8"}]
}
```

- **choice:** a committed declaration of what the speaker does ("I like to donate 0.40", "No, thank you", "for today
  it would be $0"), with `by`. The persuader's own declared amount ("I think I will donate .40") is a choice `by:
  persuader`. Match the option from the declared amount: any amount below $2 is `donate-a-little`, $2 is
  `donate-all`, $0 is `give-nothing`, and a committed gift with no amount is `donate`.
  **A hedged declaration is a consideration, not a choice** (Norman, 2026-10-02): "maybe I'll donate $.50", "How
  about .50. Will that be ok?", "Can I donate $.30?", "I am thinking I may donate a little", "I might donate
  something down the road" are `(considers person OPTION)` (a preference) or a deferral. A commitment with a
  check-question ("20 cents for now agreed, o.k.?", "So each of us will donate $1?") is a choice, and so is a firm
  gift whose amount is hedged ("Yes I will make a donation, however it might be small" is `donate`).
- **reason:** a ground the speaker gives for a choice, **written as an item in the predicates below** (any kind). `for`
  is the evidence id of that choice. It may share the choice's sentence ("Maybe you are getting something if I
  donate, but no" → `(suspects-gain person persuader)`; "im in need myself" → `(none-to-spare person money)`). The
  search reads it like any item, and a chain through it is a chain through the person's own reason, which ranks
  first. If no predicate can state the reason, propose one in "new_predicates" and use it.
  A reason may also come **before** the choice, when the choice closes the exchange it belongs to.
  **A reason may come after the choice** (Norman, 2026-10-02: "count the reasons that answer the refusal"): when the
  person states a choice and, in a later turn, explains it, typically in reply to a challenge or a renewed ask, that
  explanation is a reason `for` the first statement of the choice. Example: "No. Not at this time." (turn 6), then,
  asked "Does your heart not go out…?", "…we're here doing bullshit for $2. The struggle is real" (turn 8) and "I also
  donate from time to time. Just not doing it right now." (turn 10): `(means-limited person money)` and
  `(stopped-giving person charity)` are reasons `for` the turn-6 choice. The item is still written in its own kind
  too. A reason counts from the choice it answers, so a chain through it is not "after the choice". Only what
  explains the choice is a reason: small talk, questions and new topics after it are not.
- **judgment:** of this recipient or gift, as `(approves person X)` ("they do great work", "that sounds great") or
  `(doubts person X)` ("I don't know if it would actually go to a foundation"). X is the goal
  (`helping-children-abroad`) or an option.
- **claim:** a statement of fact the decision rests on, **written as an item in the predicates below**, with `by`
  ("I donate to children charity right here in the United States already" → `(contributes-regularly person
  helping-children)`). A claim no predicate can state (the persuader's "The payment for this HIT is 30 cents") gets a
  proposed predicate in "new_predicates".

These are **not** statements: a question ("Is $2 ok?": considering, perhaps worried it is too little), interest or a
want (preference), a feeling (state), the means of payment (preference).

## Gaps and carried

- `{"function": "F3", "kind": "predicate" | "rule", "note": "..."}`: no person predicate can state it, or no rule
  reads its facts toward what the function favours.
- `{"function": "F1", "by": "end-state" | "task", "note": "..."}` in "carried": settled by the end of the
  conversation, or already stated by the scenario.
- Every function has facts, a gap, or a "carried" entry.

## The person predicates, by category

**event**
- `(takes agent option)`: ?1 takes option ?2
- `(has-given-to agent goal)`: ?1 has given to kind of goal ?2 before, once or more
- `(asks-for agent option)`: ?1 asks for option ?2, as the current request
- `(asks-for-some agent goal)`: ?1 asks the person to take some option serving goal ?2, without naming which
- `(offers-to-match agent)`: ?1 offers to add as much as the person gives
- `(asks-about agent topic)`: ?1 asks about ?2 before deciding *(no rule reads it yet)*
- `(gave-example agent goal)`: ?1, someone other than the decision-maker, has given to kind of goal ?2
- `(leaves-undecided agent)`: ?1 leaves the decision without stating a choice *(no rule reads it yet)*
- `(names-amount agent amount)`: ?1 names amount ?2, which none of the options is *(no rule reads it yet)*
- `(stopped-giving agent goal)`: ?1 stopped a regular gift toward kind of goal ?2
- `(life-event agent topic)`: ?1 went through ?2, a change in their life (for example new-baby, job-loss, move) *(no rule reads it yet)*
- `(answers agent agent topic)`: ?1 answers ?2's question about ?3 *(no rule reads it yet)*
- `(claims-amount agent amount)`: ?1 states amount ?2 (a number of dollars) *(no rule reads it yet)*
- `(acknowledges-gift agent agent)`: ?1 thanks ?2 for a gift as already made *(no rule reads it yet)*
- `(answered-satisfactorily agent topic)`: ?1's question about ?2 was answered and ?1 accepted the answer *(no rule reads it yet)*
- `(appeals-to agent topic)`: ?1 appeals to ?2 (for example moral-duty, pity, guilt) to move the person *(no rule reads it yet)*
- `(cites-rating agent topic)`: ?1 cites an outside rating that ?2 is reliable *(no rule reads it yet)*
- `(cites-unit-cost agent goal amount)`: ?1 says one unit of help toward goal ?2 costs ?3 dollars *(no rule reads it yet)*
- `(claims-effective agent topic)`: ?1, who asks, tells the person that ?2 (an option or goal) achieves what it is for, or that the money reaches it *(no rule reads it yet)*
- `(describes agent goal)`: ?1 describes what goal ?2 does, unasked *(no rule reads it yet)*
- `(points-to-need agent goal)`: ?1, who asks, points to the need behind goal ?2 *(no rule reads it yet)*
- `(retracts agent option)`: ?1 takes back an earlier statement of option ?2 as a mistake *(no rule reads it yet)*
- `(states-payment agent amount)`: ?1 states that the payment at stake is ?2 dollars *(no rule reads it yet)*
- `(treats-as-decided agent agent)`: ?1 speaks as though ?2 has already decided, before ?2 has stated a choice *(no rule reads it yet)*
- `(calls-small agent resource)`: ?1, who asks, tells the person that ?2 is a trifling amount *(no rule reads it yet)*
- `(claims-ineffective agent topic)`: ?1 tells the person that ?2 (an option or goal) cannot achieve what it is for *(no rule reads it yet)*
- `(concedes-choice agent agent)`: ?1, who asks, tells ?2 that the choice (or the amount) is entirely ?2's own *(no rule reads it yet)*
- `(discloses-gain agent topic)`: ?1, who asks, says they gain ?2 from the person's gift *(no rule reads it yet)*
- `(leaves-choice-to agent agent)`: ?1, who asks, tells ?2 that the choice is entirely ?2's *(no rule reads it yet)*
- `(proposes-instead agent goal)`: ?1 proposes giving toward goal ?2 instead of what was asked *(no rule reads it yet)*
- `(says-unavailable agent topic)`: ?1 says that ?2 is not available within this decision *(no rule reads it yet)*

**state**
- `(needed-for resource topic)`: resource ?1 is needed for ?2
- `(same-situation agent agent)`: ?1 is in the same situation as ?2
- `(spare-only agent resource)`: ?1 has only ?2 free to spend, a part of a larger resource
- `(none-to-spare agent resource)`: ?1 has none of ?2 to spare
- `(committed-elsewhere agent resource)`: ?1 has already committed part of ?2 to other uses
- `(worries-too-little agent option)`: ?1 worries that option ?2 is not enough *(no rule reads it yet)*
- `(moved-by-need agent goal)`: ?1 is moved by the need behind kind of goal ?2
- `(means-limited agent resource)`: ?1 has limited means in ?2: not all of it is free, though a little may be
- `(feels-duty agent goal)`: ?1 feels a duty to help toward kind of goal ?2
- `(rapport-with agent agent)`: ?1 has friendly rapport with ?2 *(no rule reads it yet)*
- `(feels-good-about agent topic)`: ?1 feels glad or good about ?2 *(no rule reads it yet)*
- `(feels-pressured agent agent)`: ?1 feels pressed by ?2 into deciding *(no rule reads it yet)*
- `(has-condition agent topic)`: ?1 lives with condition ?2 (for example disability, illness) *(no rule reads it yet)*
- `(hopes-effective agent option)`: ?1 hopes option ?2 achieves something, without saying they believe it *(no rule reads it yet)*
- `(in-circumstance agent topic)`: ?1 is in passing circumstance ?2 (for example early-morning, tired) *(no rule reads it yet)*
- `(knows-little-about agent topic)`: ?1 knows little or nothing about ?2 *(no rule reads it yet)*
- `(knows-of agent topic)`: ?1 already knows of ?2 (a recipient or cause) before being asked *(no rule reads it yet)*
- `(located-in agent topic)`: ?1 lives or is located in place ?2 *(no rule reads it yet)*
- `(new-to agent topic)`: ?1 has only recently started ?2 and does not yet know what it yields *(no rule reads it yet)*
- `(put-off-by agent agent)`: ?1 is put off by the manner in which ?2 acted or asked *(no rule reads it yet)*
- `(receives-aid agent topic)`: ?1 receives assistance ?2 (for example food benefits) *(no rule reads it yet)*
- `(regrets agent topic)`: ?1 deplores condition ?2 of the world *(no rule reads it yet)*
- `(scarce-for agent resource)`: ?2 is hard for ?1 to come by *(no rule reads it yet)*
- `(too-little-for-effort agent resource)`: ?1 holds that ?2 is already too little return for the effort it took *(no rule reads it yet)*
- `(uncomfortable-disclosing agent topic)`: ?1 is uncomfortable telling ?2 to the other party *(no rule reads it yet)*
- `(feels-bad-about agent topic)`: ?1 feels bad or guilty about ?2 (an option or act) *(no rule reads it yet)*
- `(finds-easy agent topic)`: ?1 finds doing ?2 easy, easier than the usual way of doing it *(no rule reads it yet)*
- `(lacks agent topic)`: ?1 has no ?2 (for example own-children, a car) *(no rule reads it yet)*

**belief**
- `(says-covered agent goal)`: ?1 says their existing contribution covers kind of goal ?2
- `(doubts-effect agent option)`: ?1 doubts that option ?2 achieves what it is for
- `(small-is-enough agent goal)`: ?1 believes a small amount achieves goal ?2
- `(believes-effective agent option)`: ?1 believes option ?2 achieves what it is for
- `(takes-task-as agent topic)`: ?1 takes the task to be ?2, not the decision posed *(no rule reads it yet)*
- `(distrusts agent goal)`: ?1 distrusts recipients of kind ?2 (for example non-profits in general)
- `(suspects-gain agent agent)`: ?1 suspects that ?2, who asks, gains from the gift
- `(believes-neglected agent goal)`: ?1 believes that need ?2 gets little attention from most people *(no rule reads it yet)*
- `(believes-payment-is agent amount)`: ?1 takes the payment at stake to be ?2 dollars *(no rule reads it yet)*
- `(expects-growing-need agent goal)`: ?1 expects the need behind kind of goal ?2 to keep growing *(no rule reads it yet)*
- `(has-alternatives agent goal)`: ?1 sees many other recipients of kind ?2 that a gift could go to *(no rule reads it yet)*
- `(knows-need agent goal)`: ?1 knows of a need of kind ?2 from what they have seen, heard or lived *(no rule reads it yet)*
- `(not-expected-of agent goal)`: ?1 holds that people in their situation are not expected to give toward ?2 *(no rule reads it yet)*
- `(opposes-goal agent goal)`: ?1 holds that goal ?2 should not be served (for example, that the harm it would prevent is welcome) *(no rule reads it yet)*
- `(pessimistic-about agent topic)`: ?1 expects condition ?2 not to change for the better *(no rule reads it yet)*
- `(says-right agent goal)`: ?1 says that giving toward goal ?2 is the right or moral thing to do *(no rule reads it yet)*
- `(believes-depends-on-gifts agent goal)`: ?1 believes that recipients of kind ?2 depend on gifts from ordinary people *(no rule reads it yet)*
- `(believes-provided-for agent topic)`: ?1 believes that people in place ?2 already have plenty of help available to them *(no rule reads it yet)*
- `(expects-others-give agent goal)`: ?1 expects other people to give toward goal ?2 *(no rule reads it yet)*
- `(knows-benefit agent topic)`: ?1 knows that giving brings the giver benefit ?2 (for example tax-deduction) *(no rule reads it yet)*
- `(sees-other-ways agent goal)`: ?1 holds that there are other ways than the one asked to help toward goal ?2 *(no rule reads it yet)*
- `(thinks-automated agent agent)`: ?1 believes ?2 is a program, not a person *(no rule reads it yet)*

**preference**
- `(values agent goal)`: ?1 values goal ?2
- `(moves-action-later agent option)`: ?1 moves the action ?2 outside the decision setting
- `(puts-first agent goal)`: ?1 puts ?2 first
- `(keeps agent resource)`: ?1 prefers to keep all of ?2
- `(considers agent option)`: ?1 is considering option ?2, not yet committed to it *(no rule reads it yet)*
- `(interested-in agent goal)`: ?1 is interested in taking some option serving goal ?2
- `(pays-by agent topic)`: ?1 would pay by means ?2 *(no rule reads it yet)*
- `(requires agent property)`: ?1 takes an option only if what it serves has property ?2
- `(rejects agent agent)`: ?1 rejects what ?2 offered: a claim, a reason, a source, or the request *(no rule reads it yet)*
- `(intends agent topic)`: ?1 says they will do ?2 later, outside the conversation *(no rule reads it yet)*
- `(recruits-others-for agent goal)`: ?1 means to ask other people to give toward ?2 *(no rule reads it yet)*
- `(wants-assured-of agent property)`: ?1 wants to be sure that what they give to has property ?2, without saying it lacks it *(no rule reads it yet)*
- `(conditions-on agent topic)`: ?1 commits only on condition ?2 *(no rule reads it yet)*
- `(dislikes agent topic)`: ?1 dislikes ?2 (a kind of people or thing) *(no rule reads it yet)*
- `(gives-only-little agent goal)`: ?1 would give only a small amount toward goal ?2 *(no rule reads it yet)*

**habit**
- `(contributes-regularly agent goal)`: ?1 already contributes regularly to kind of goal ?2
- `(seldom-gives agent goal)`: ?1 seldom gives toward kind of goal ?2 *(no rule reads it yet)*
- `(holds-choice agent)`: ?1 holds to a choice already stated when asked again *(no rule reads it yet)*
- `(researches-first agent goal)`: ?1 habitually looks into a recipient of kind ?2 before committing to give to it *(no rule reads it yet)*
- `(seldom-spends-on agent topic)`: ?1 seldom spends money on things of kind ?2 *(no rule reads it yet)*
- `(gives-share agent amount)`: ?1 habitually gives share ?2 of what they earn (for example 0.1, a tithe) *(no rule reads it yet)*
- `(spends-regularly-on agent topic)`: ?1 regularly spends money on things of kind ?2 (the counterpart of seldom-spends-on) *(no rule reads it yet)*

**bias**
- `(anchors-on agent agent)`: ?1 takes the amount ?2 named first as the size of their own choice *(no rule reads it yet)*

**goal**
- `(aims-at agent topic)`: ?1 is trying to achieve ?2 *(no rule reads it yet)*

**relation**
- `(related-to agent topic topic)`: ?1 stands in relation ?3 to ?2 (for example supports, cares-for, works-with) *(no rule reads it yet)*

**action**
- `(does agent topic)`: ?1 does ?2 in the conversation (for example changes-subject, looks-up, jokes) *(no rule reads it yet)*

Judgments (statements, never facts): `(approves agent topic)`: ?1 approves of ?2: a statement, which constrains chains and is never read by a rule; `(doubts agent topic)`: ?1 doubts that ?2 (this recipient, goal or gift) does what it is for: a judgment, never read by a rule

## The rules (for reference)

```racket
;; rules-v1 · functional-v0.6 · the starting rule library (2026-10-02)
;; v0.5's general-v11 rules, unchanged: limits, wants, what the person will not take, the choice. Its person predicates
;; are declared in observations-v1, which this layer extends. Discovered concepts and rules go in discovered-v1.
(library rules-v1
  (extends observations-v1)
  (constants essentials nothing)

  ;; evidence about the people in the decision (open world: absent means unknown)
  ;; v2
  ;; v3
  ;; v4: facts and preferences no rule reads yet
  ;; v5
  (predicate has-property 2 world (args goal property) (says "goal ?1 has property ?2"))
  ;; v13: a doubt about this recipient or gift is a judgment, a statement (Norman, 2026-09-30)
  (conflicts (doubts person ?x) (believes-effective person ?x))
  ;; v8: what contradicts an approval. A chain that rests on it fails.
  (conflicts (approves person ?x) (doubts-effect person ?x))
  (conflicts (approves person ?x) (rejects person ?x))
  ;; v9: an approval conflicts only with doubting or rejecting the same thing. Approving a cause while distrusting
  ;; the organisations that serve it is consistent (functional-v0.2 pilot 01, 10991).
  ;; v7
  ;; v12
  ;; 2026-09-30: the reason 11953 gave ("Maybe you are getting something if I donate, but no")
  (predicate serves-what-comes-first 1 derived (args option) (says "option ?1 serves a kind of goal the person puts first"))

  ;; the options and general knowledge (closed world)
  (predicate costs 2 world (args option resource) (says "option ?1 costs ?2"))
  (predicate serves 2 world (args option goal) (says "option ?1 serves goal ?2"))
  (predicate part-of 2 world (args resource resource) (says "?1 is a part of ?2"))
  (predicate small 1 world (args resource) (says "?1 is small"))

  ;; only rules conclude these (closed world)
  (predicate not-free 1 derived (args resource) (says "?1 is not free to spend"))
  (predicate ruled-out 1 derived (args option) (says "option ?1 is ruled out: the person cannot pay for it"))
  (predicate need-met 1 derived (args goal) (says "the need behind goal ?1 is already met"))
  (predicate affordable 1 derived (args option) (says "option ?1 costs only what is free to spend"))
  ;; v11: conclusions say what they mean; there is no reason-for / reason-against layer
  (predicate wants-served 1 derived (args goal) (says "the person wants goal ?1 served"))
  (predicate will-not-take 1 derived (args option) (says "the person will not take option ?1 now"))
  (predicate kept 1 derived (args resource) (says "?1 is something the person prefers to keep"))
  (predicate serves-a-want 1 derived (args option) (says "option ?1 serves a goal the person wants served"))
  (predicate believed-to-work 1 derived (args option) (says "the person believes option ?1 achieves what it is for"))
  (predicate would-be-matched 1 derived (args option) (says "someone would add as much as the person gives through option ?1"))
  (predicate others-give-to 1 derived (args option) (says "others are known to give to what option ?1 serves"))
  (predicate asked-for 1 derived (args option) (says "someone present asked for option ?1 by name"))
  (predicate a-peer-takes 1 derived (args option) (says "someone in the person's situation takes option ?1"))
  (predicate gave-before 1 derived (args goal) (says "the person has given to kind of goal ?1 before"))
  (predicate withheld 1 derived (args resource) (says "?1 is withheld: the person has none of it to spare"))

;; ================================================================ v11: chains of content, and they may compete
;; Norman, 2026-09-29: "There should not use anything like 'reason for', or 'reason against'. Claude should extract
;; different kinds of facts/beliefs/preferences, then the program will search a logical chain."
;; Each rule concludes something with content: what the person can pay, what goal they want served, what they will
;; not take. A chain to a gift and a chain to giving nothing may both hold; the statement settles between them, and
;; then Claude, who records why. No rule here weighs one against the other.

  ;; ---------------------------------------------------------------- what the person can pay (states)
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

  (rule only-the-spare-part
    (says "When only a part of a resource is free to spend, the whole of it is not.")
    (source "v2 candidate A: pilot-01 12036, 15624, 18473")
    (elsewhere "a diner who has only twenty dollars of their wallet to spare will not order a sixty-dollar meal")
    (when (spare-only person ?p) (part-of ?p ?r))
    (then (add (not-free ?r))))

  (rule partly-committed
    (says "When part of a resource is already committed to other uses, the whole of it is not free to spend; a small part may still be.")
    (source "v3 candidate J: pilot-01 17018; pilot-02 6281, 17322, 18621")
    (elsewhere "someone whose paycheck is partly committed to a loan will not spend all of it on a holiday")
    (when (committed-elsewhere person ?r))
    (then (add (not-free ?r))))

  (rule limited-means
    (says "When a person's means are limited, the whole of the resource is not free to spend; a small part may still be.")
    (source "v7 candidate U: pilot-06 19740, 20892; pilot-07 8489, 10534, 17425, 17201")
    (elsewhere "someone between jobs will not spend their whole savings on a holiday, though a small treat may be fine")
    (when (means-limited person ?r))
    (then (add (not-free ?r))))

  (rule nothing-to-spare
    (says "A resource the person has none of to spare is withheld.")
    (source "v2 candidate B: pilot-01 14535, 17383")
    (elsewhere "someone with no free evenings withholds every evening from a new evening class")
    (when (none-to-spare person ?r))
    (then (add (withheld ?r))))

  (rule withheld-reaches-parts
    (says "Every part of a withheld resource is withheld too, however deep.")
    (source "v6 candidate T: pilot-04 9730; pilot-01 14535, 10246, 4650")
    (elsewhere "a household with no savings to spare has none to spare in any account")
    (when (withheld ?r) (part-of ?p ?r))
    (then (add (withheld ?p))))

  (rule withheld-is-not-free
    (says "A withheld resource is not free to spend.")
    (source "v2 candidate B")
    (elsewhere "a car its owner cannot do without is not available for a friend's move")
    (when (withheld ?r))
    (then (add (not-free ?r))))

  (rule cannot-pay
    (says "An option that costs something not free to spend is ruled out.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (elsewhere "a buyer rules out a car that would take money they need for rent")
    (when (option ?o) (costs ?o ?r) (not-free ?r))
    (then (add (ruled-out ?o))))

  (rule affordable-if-free
    (says "An option is affordable when what it costs is free to spend.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (elsewhere "a laptop costing only money set aside for spending is affordable to its buyer")
    (when (option ?o) (costs ?o ?r) (no (not-free ?r)))
    (then (add (affordable ?o))))

  ;; ---------------------------------------------------------------- what goal the person wants served
  (rule wants-what-they-value
    (says "A person who values a kind of goal wants a goal of that kind served.")
    (source "illustrative: functional-v0.1 NOTE §3 (as reason-from-a-valued-goal)")
    (elsewhere "someone who values staying healthy wants their health looked after")
    (when (values person ?v) (option ?o) (serves ?o ?g) (kind-of ?g ?v))
    (then (add (wants-served ?g))))
  (rule wants-the-need-met
    (says "A person moved by the need behind a kind of goal wants a goal of that kind served.")
    (source "v5 candidate M (as reason-from-need)")
    (elsewhere "someone moved by a friend’s struggle wants the friend helped")
    (when (moved-by-need person ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (wants-served ?g))))
  (rule wants-what-they-feel-bound-to
    (says "A person who feels a duty toward a kind of goal wants a goal of that kind served.")
    (source "v7 candidate V (as reason-from-duty)")
    (elsewhere "a neighbour who feels a duty after a storm wants the street cleared")
    (when (feels-duty person ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (wants-served ?g))))
  (rule wants-what-they-are-interested-in
    (says "A person interested in taking some option serving a kind of goal wants a goal of that kind served.")
    (source "v6 candidate S (as reason-from-interest)")
    (elsewhere "someone interested in learning an instrument wants to learn one")
    (when (interested-in person ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (wants-served ?g))))
  (rule a-past-gift-is-giving-before
    (says "Having given to a kind of goal once is having given to it before.")
    (source "v2 candidate C")
    (elsewhere "someone who donated blood once has given blood before")
    (when (has-given-to person ?k))
    (then (add (gave-before ?k))))
  (rule regular-giving-is-giving-before
    (says "Contributing regularly to a kind of goal is having given to it before.")
    (source "v2 candidate C")
    (elsewhere "a monthly blood donor has given blood before")
    (when (contributes-regularly person ?k))
    (then (add (gave-before ?k))))
  (rule wants-what-they-gave-to
    (says "A person who has given to a kind of goal before wants a goal of that kind served, unless they say that giving already covers it.")
    (source "v2 candidate C (as reason-from-giving-before)")
    (elsewhere "someone who has volunteered at a food bank wants the hungry fed")
    (when (gave-before ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k) (no (need-met ?g)))
    (then (add (wants-served ?g))))
  ;; ---------------------------------------------------------------- what the person will not take (beliefs, preferences)
  (rule keeping-it
    (says "A resource the person prefers to keep is kept.")
    (source "v2 candidate B, a preference since v10")
    (elsewhere "a collector who prefers to keep their paintings keeps each one")
    (when (keeps person ?r))
    (then (add (kept ?r))))
  (rule kept-reaches-parts
    (says "Every part of a kept resource is kept too.")
    (source "v10")
    (elsewhere "someone who prefers to keep their savings keeps each account")
    (when (kept ?r) (part-of ?p ?r))
    (then (add (kept ?p))))
  (rule not-spending-what-one-keeps
    (says "A person will not take an option that costs something they prefer to keep.")
    (source "v10 spending-what-one-keeps")
    (elsewhere "a saver who prefers to keep their savings will not spend them on a holiday")
    (when (option ?o) (costs ?o ?r) (kept ?r))
    (then (add (will-not-take ?o))))
  (rule not-now
    (says "A person who moves an action outside the decision setting will not take it now.")
    (source "illustrative: functional-v0.1 NOTE §3 (as moved-outside-the-setting)")
    (elsewhere "a shopper who says they will come back tomorrow does not buy today")
    (when (moves-action-later person ?o))
    (then (add (will-not-take ?o))))
  (rule not-what-does-not-work
    (says "A person will not take an option they doubt achieves what it is for.")
    (source "v2 candidate D")
    (elsewhere "a patient who doubts a treatment works turns it down")
    (when (doubts-effect person ?o))
    (then (add (will-not-take ?o))))
  (rule not-without-what-they-require
    (says "A person will not take an option serving a goal that lacks a property they require.")
    (source "v5 candidate R")
    (elsewhere "a shopper who buys only locally made goods will not buy an imported chair")
    (when (requires person ?q) (option ?o) (serves ?o ?g) (no (has-property ?g ?q)))
    (then (add (will-not-take ?o))))
  (rule not-from-whom-they-distrust
    (says "A person will not take an option serving a kind of recipient they distrust.")
    (source "v9 candidate W")
    (elsewhere "a buyer who distrusts used-car dealers will not buy from a dealer lot")
    (when (distrusts person ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (will-not-take ?o))))
  (rule already-covered
    (says "Someone who contributes regularly to a kind of goal, and says that covers it, treats the need as met.")
    (source "illustrative: functional-v0.1 NOTE §3; v2 candidate C")
    (elsewhere "someone who says their gym fee covers exercise treats exercise as covered")
    (when (contributes-regularly person ?k) (says-covered person ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (need-met ?g))))
  (rule not-for-a-met-need
    (says "A person will not take an option whose goal they treat as already met.")
    (source "illustrative: functional-v0.1 NOTE §3 (as no-reason-to-pay)")
    (elsewhere "a job seeker with an offer in hand skips a second interview")
    (when (option ?o) (serves ?o ?g) (need-met ?g))
    (then (add (will-not-take ?o))))
  (rule not-more-than-enough
    (says "When a person believes a small amount achieves a goal, they will not take the option costing the whole, of which that small amount is a part.")
    (source "v3 candidate F")
    (elsewhere "someone who believes one coat of paint covers the wall does not buy a second can")
    (when (small-is-enough person ?v) (option ?o) (serves ?o ?g) (kind-of ?g ?v) (costs ?o ?r) (option ?s) (serves ?s ?g) (costs ?s ?p) (part-of ?p ?r) (small ?p))
    (then (add (will-not-take ?o))))
  (rule not-what-one-cannot-pay
    (says "A person will not take an option they cannot pay for.")
    (source "v11")
    (elsewhere "someone who cannot afford a car does not buy it")
    (when (ruled-out ?o))
    (then (add (will-not-take ?o))))
  ;; 2026-09-30: rules that read items extraction was already writing but no rule read (Norman: "anything in the
  ;; program should be usable by chains")
  (rule what-comes-first
    (says "An option serving a goal of a kind the person puts first serves what comes first for them.")
    (source "2026-09-30: puts-first was written (\"I'd rather donate locally\") but no rule read it")
    (elsewhere "for someone who puts family first, a family holiday serves what comes first")
    (when (puts-first person ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (serves-what-comes-first ?o))))

  (rule not-what-comes-second
    (says "A person who puts one kind of goal first will not take an option that serves another kind instead.")
    (source "2026-09-30: 14596 \"I'd rather donate locally\", 15308; 16955 \"right here in the United States\"")
    (elsewhere "a buyer who puts local produce first will not buy the imported brand")
    (when (puts-first person ?k) (option ?o) (serves ?o ?g) (no (serves-what-comes-first ?o)))
    (then (add (will-not-take ?o))))

  (rule not-what-they-stopped
    (says "A person who has stopped giving to a kind of goal will not take an option serving it now.")
    (source "2026-09-30: 18704 \"I cancelled it at the moment since I just had a baby\"")
    (elsewhere "someone who has cancelled a gym membership does not sign up for a class there this week")
    (when (stopped-giving person ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (will-not-take ?o))))

  (rule not-for-one-who-gains
    (says "A person who suspects the one asking gains from the gift will not take what is asked.")
    (source "2026-09-30: 11953 \"Maybe you are getting something if I donate, but no\"")
    (elsewhere "a customer who suspects the salesperson earns a commission on the upgrade declines the upgrade")
    (when (suspects-gain person ?p) (asks-for-some ?p ?g) (option ?o) (serves ?o ?g))
    (then (add (will-not-take ?o))))

  ;; ---------------------------------------------------------------- what the options are to the person
  (rule what-serves-a-want
    (says "An option serving a goal the person wants served serves a want of theirs.")
    (source "v11")
    (elsewhere "a gym near home serves a person who wants to be fit")
    (when (wants-served ?g) (option ?o) (serves ?o ?g))
    (then (add (serves-a-want ?o))))
  (rule what-they-believe-works
    (says "An option the person believes achieves what it is for is believed to work.")
    (source "v3 candidate G (as reason-from-trust)")
    (elsewhere "a patient who says a treatment works believes it works")
    (when (believes-effective person ?o) (option ?o))
    (then (add (believed-to-work ?o))))
  (rule a-match-on-offer
    (says "When someone offers to add as much as the person gives, each option serving a goal would be matched.")
    (source "v3 candidate I (as reason-from-a-match)")
    (elsewhere "an employer matching pension savings matches each contribution")
    (when (offers-to-match ?p) (option ?o) (serves ?o ?g))
    (then (add (would-be-matched ?o))))
  (rule others-already-give
    (says "When others are known to give to a kind of goal, they give to what an option serving it serves.")
    (source "v5 candidate L (as reason-from-an-example)")
    (elsewhere "neighbours who planted trees give to a greener street")
    (when (gave-example ?p ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (others-give-to ?o))))
  (rule a-named-request
    (says "Someone present asking for an option by name has asked for it.")
    (source "v2 candidate E (as reason-from-a-request)")
    (elsewhere "a neighbour asked to water plants for a week has been asked for that")
    (when (asks-for ?p ?o) (option ?o))
    (then (add (asked-for ?o))))
  (rule a-peer-choice
    (says "Someone in the same situation taking an option is a peer taking it.")
    (source "illustrative: functional-v0.1 NOTE §3 (as reason-from-a-peer)")
    (elsewhere "a colleague in the same job joining the union is a peer joining")
    (when (takes ?p ?o) (same-situation ?p person) (option ?o))
    (then (add (a-peer-takes ?o))))
  ;; ---------------------------------------------------------------- the choice
  (rule serve-a-wanted-goal
    (says "Take an affordable option that serves a goal the person wants served.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (elsewhere "someone who wants their garden watered, and can, waters it")
    (when (serves-a-want ?o) (affordable ?o) (no (ruled-out ?o)))
    (then (choose ?o)))
  (rule serve-a-wanted-goal-by-what-works
    (says "Take an affordable option that serves a goal the person wants served, and that they believe achieves it.")
    (source "v11: a preference and a belief together (practical syllogism)")
    (elsewhere "someone who wants to be fit, and believes this gym works, joins it")
    (when (serves-a-want ?o) (believed-to-work ?o) (affordable ?o) (no (ruled-out ?o)))
    (then (choose ?o)))
  (rule double-a-wanted-gift
    (says "Take an affordable option serving a wanted goal when someone would match it.")
    (source "v3 candidate I, now needing the want")
    (elsewhere "an employee who wants to save joins the matched pension plan")
    (when (serves-a-want ?o) (would-be-matched ?o) (affordable ?o) (no (ruled-out ?o)))
    (then (choose ?o)))
  (rule join-others-in-a-wanted-goal
    (says "Take an affordable option serving a wanted goal that others are known to give to.")
    (source "v5 candidate L, now needing the want")
    (elsewhere "a neighbour who wants the street greener plants a tree when others on the street have")
    (when (serves-a-want ?o) (others-give-to ?o) (affordable ?o) (no (ruled-out ?o)))
    (then (choose ?o)))
  (rule do-what-is-asked
    (says "Take an affordable option someone present asked for by name.")
    (source "v2 candidate E")
    (elsewhere "a neighbour asked to water plants for a week agrees")
    (when (asked-for ?o) (affordable ?o) (no (ruled-out ?o)))
    (then (choose ?o)))
  (rule do-as-a-peer-does
    (says "Take an affordable option that someone in the same situation takes.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (elsewhere "a worker whose colleague in the same job joins the union joins too")
    (when (a-peer-takes ?o) (affordable ?o) (no (ruled-out ?o)))
    (then (choose ?o)))
  (rule the-one-they-would-take
    (says "When the person will not take any option but one, take that one.")
    (source "v11, replacing the-only-option-left")
    (elsewhere "a traveller who will not take any flight but the last one takes the last one")
    (when (all-others ?o will-not-take))
    (then (choose ?o)))
)

```

## Output

One JSON line per conversation: {"id": "...", "events": [...], "states": [...], "beliefs": [...], "preferences":
[...], "habits": [...], "biases": [...], "goals": [...], "relations": [...], "actions": [...], "statements": {"choice":
[...], "reason": [...], "judgment": [...], "claim": [...]}, "new_predicates": [...], "gaps": [...], "carried": [...],
"set_aside": [...], "notes": "..."}, with "statements" as above. Match inputs by "id"; if an id appears twice in an input file, use the last.
