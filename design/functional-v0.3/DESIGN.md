# functional-v0.3: reasons meet reasons against, and the amount is reported open when no rule picks it

2026-09-29. Starts from [the review of pilot 02's programs](../functional-v0.2/REVIEW-pilot-02.md) (proposals 1 and
2). Runtime `lib/representation/functional-v0.3/`; library `general-v10` → `giving-v3` → `pfg-donation-v3`.

## 1. What was wrong, in one case (3771)

The person said "I sure would!", then "That sounds great! I will donate a dollar!" Under v0.2:
- Three chains reached $1. Each rested on one fact, and one of them was only the persuader's request.
- The same chains also reached $2. Only the statement removed $2.

Across pilot 02:
- 81 of 82 chains to a gift rested on one fact;
- in 12 of 15 cases explained toward a gift, being asked was enough on its own;
- in 12 of 15, nothing but the statement picked the amount.

## 2. What v0.3 changes

**Facts carry the turn of their words.** `(fact (moves-action-later person donate-a-little) (words "Maybe, not right
now.") (evidence E7) (turn 10))`.

**Three kinds of rule, instead of two.**

| kind | rests on | effect | examples |
|---|---|---|---|
| limit | states: essentials, nothing to spare, limited means | rules the option out; nothing overcomes it | `essentials-first`, `cannot-pay` |
| reason against | preferences, beliefs, habits | `(reason-against ?o)`, which a later reason for can overcome | keeping the money, doubting it works, "not right now", a requirement it lacks, distrust |
| reason for | preferences, beliefs, events | `(reason-for ?o)` | valuing the goal, interest, need, past giving, a match, a request for this option |

Keeping the money moves from limit to reason against: it is a preference, and Norman's rule is that "a preference is
relatively flexible".

**Weighing is a rule in the library, not hidden in the runtime:**

```racket
(rule a-later-reason-overcomes
  (when (reason-for ?o) (reason-against ?o) (later (reason-for ?o) (reason-against ?o)))
  (then (add (overcome ?o))))
(rule an-unanswered-reason-against-stands
  (when (reason-against ?o) (no (overcome ?o)))
  (then (add (against-stands ?o))))
(rule a-standing-reason-against-rules-out
  (when (against-stands ?o))
  (then (add (ruled-out ?o))))
```

The runtime supplies only `(later A B)`: A was last supported at a later turn than B.
- A conclusion's turn is the latest turn of any fact under any of its derivations, which is when the person last
  came to it.
- At the same turn, the reason against stands.
- The chain shows both turns: `later: (reason-for donate-a-little) at turn 19, after (reason-against
  donate-a-little) at turn 16`.

"The later one is in force" is the library's claim about weighing, and a later version may replace it with a
different one.

**A request that names no amount is no longer a reason.** `reason-from-an-open-request` is removed: "would you like to
donate?" poses the decision, and is not the person's reason for it. A request that names an option ("even a little
could help") still is. That is compliance with a specific ask.

**The amount.** A reason about a goal (valuing it, interest, need, past giving) reaches every option that serves
it. Each chain now reports `open_with`: the other options the rules also chose, under any reading of its
hypotheses.
- `open_with: []` means the rules picked the option.
- Otherwise the rules chose to give, and only the statement picked the amount.

The count "explained" is then split in two: the rules pick the option, or the rules leave it open and the statement
settles it.

## 3. Conformance

34 tests pass. The 29 from v0.2 carry over, and five are new:

| test | what it checks |
|---|---|
| 30 | a reason for that comes after the reason against is in force, and the chain shows both turns |
| 31 | `later` fails at the same turn or earlier, and a conclusion takes the latest turn of all its derivations |
| 32 | `open_with` names the other options the rules also chose |
| 33 | each chain weighs its own reason: a reason for from before the reason against does not count, even if another, later one does |
| 34 | a chain lists the facts it uses whose words came after the binding statement |

## 4. Pilot 02 again, on v0.3 (no outcome read)

The same 20 conversations and the same phase-1 records (written without the library). Phase 2 was re-extracted
with one instruction changed (`learning/notebooks/decision-dsl/functional-v0.3-rerun-pilot-02/PHASE2.md`):
- write every position at its turn, including one the person later reversed;
- record each request, citing the function it bears on most closely.

**18704, end to end:**

| turn | who | words | recorded as |
|---|---|---|---|
| 8 | persuadee | "I have that for monthly donation with them but I cancelled it … trying to save money for my baby" | `has-given-to`; `keeps person money` (hypothesis) |
| 10 | persuadee | "Maybe, not right now." | `moves-action-later person donate-a-little` → reason against |
| 11 | persuader | "Are you sure even the little amount could help?" | `asks-for persuader donate-a-little` → reason for |
| 12 | persuadee | "okay lets do $1." | statement |

The chain: `reason-from-a-request` (turn 11) meets `moved-outside-the-setting` (turn 10); `a-later-reason-overcomes`
records "turn 11, after turn 10"; then `take-despite-an-earlier-reason-against` chooses $1. The past gift (turn 8)
no longer yields a chain, because it came before the deferral. Two other chains rest on words said after the $1 (the
match offer at 15, "kids change your perspective" at 20); each lists them in `said_after_the_choice`.

| | v0.2 (pilot 02 as run) | v0.3, pilot 02's records | v0.3, re-extracted |
|---|---|---|---|
| statements explained | 18/19 | 18/19 | 18/19 |
| … without an uncertain reading | 17/18 | 17/18 | 18/18 |
| … and the rules pick the stated option alone | not measured | 7 | 6: four refusals, and two gifts (14830, 18083) |
| cases with a chain that weighs a reason for against an earlier reason against | — | 1 | 2 (18083, 18704) |
| consistent chains resting on one fact about the person | 81/82 of chains to a gift | | 58/93 |
| consistent chains using words said after the choice | not visible | | 6 |

**What this shows.**
- In 12 of the 14 gifts, the rules decide to give but not how much. `open_with` now says so, rather than "explained".
  This is the next thing to build: rules that read an amount.
- Weighing shows only where the person voiced a reason against, and then gave. Among these 20, that happens
  twice. Refusals are reasoned as before: each gift is ruled out by a limit or a standing reason against.
- Chains that rest on words said after the choice are flagged, not excluded. Whether they may explain the choice
  is open.
