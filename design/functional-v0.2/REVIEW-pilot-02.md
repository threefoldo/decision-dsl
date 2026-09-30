# Review of the pilot-02 programs: what they say, against the conversations

2026-09-29. All 20 programs (`learning/notebooks/decision-dsl/functional-v0.2-pilot-02/data/pfg-donation-v2/programs/`)
were read against their conversations. The scores do not matter here. The question is whether each program says what
the person said, and whether the chains are reasoning.

## 1. One case, end to end: 3771

The conversation, as the program uses it:
- persuader: "would you like to donate some of your payment?" → persuadee: "I sure would!"
- persuadee: "Do you know what part of the charity my donation would go to?"
- persuader: "the research team will collect all donations and send it to Save the Children."
- persuadee: "That sounds great! I will donate a dollar!"

The program has 6 facts, and the runtime finds three chains to $1. Each one is
`one fact → affordable-if-free → take-an-affordable-option-with-a-reason`:

| chain | the one fact about the person it rests on |
|---|---|
| 1 | `(asks-for-some persuader helping-children-abroad)`: the persuader asked |
| 2 | `(believes-effective person donate-a-little)`: "That sounds great!" |
| 3 | `(interested-in person helping-children-abroad)`: "I sure would!" |

Every chain is one reason, then two bookkeeping steps. The same three chains also reach **$2**. What removes $2 is
only the statement "I will donate a dollar". Nothing in the program says why a dollar and not two.

## 2. The same pattern across all 20

| | count |
|---|---|
| chains to a gift, each resting on **exactly one** fact about the person | **81 of 82** |
| cases explained toward a gift where **being asked** is enough on its own | **12 of 15** |
| cases where chains reach both $2 and a small part, so only the statement picks the amount | **12 of 15** |

So "explained" mostly means this: the person was asked, giving was affordable, and the statement chose the amount.
That is close to what Norman rejected on 2026-09-27: "the DSL program basically predicts the answer based on the
relations extracted from LLM; there is nothing about reasoning or the person." The steps are now separate rules, but
no chain weighs one thing against another. Any single positive fact is enough.

## 3. Wrong readings (the fact does not say what the words say)

| case | words (turn) | written as | what the words are about |
|---|---|---|---|
| 8302 | "Hopefully things will change for the better…" / "But probably not because money talks" (13–14) | `doubts-effect person donate-all` and `donate-a-little` | politics and the world, in reply to the persuader's remark. Not the charity. |
| 8302 | "I also donate from time to time. Just not doing it right now." (10) | `moves-action-later person donate-*` | the person's own giving has paused (a habit), not "I'll decide this later" |
| 18083 | persuader: "I would also donate around $1 to $2" (19) | `same-situation persuader person` | the persuader's amount. The same persuader said they earn $1500 a month (turn 7), so the words say nothing about sharing a situation. |
| 18311 | "I don't spend much on useless stuff." (18) | `rejects person persuader` | a rebuttal of the persuader's "snacks" argument |
| 18704 | "I have that for monthly donation with them but I cancelled it at the moment" (8) | `has-given-to person helping-children-abroad` | a regular gift that was **stopped**. The stopping, which Norman gave as the example of an event, is lost. |
| 18704 | "Maybe, not right now." (10), then pressure, then "okay lets do $1." (12) | nothing | a deferral that was overturned: the turning point of the conversation |
| 19552 | the task description (E1) | `leaves-undecided person`, with the analyst's paraphrase in `words` | nothing the person said |

`rejects person persuader` is a catch-all. It holds four different things: suspicion that the persuader profits
(11953); scolding the request (12167, twice); and the rebuttal above (18311).

## 4. Structural defects: the representation forces them

**a. Beliefs are attached to an option, so one sentence becomes two facts.** "I don't know if it would actually go
to a foundation" is about **the charity**. The predicates take an option, `(doubts-effect person donate-all)`, so
extraction copies the sentence onto each option. 10 sentences were copied this way. In 18083 the two copies got
**different** readings: certain for $2, a hypothesis for $1. One sentence ended up read two ways.

**b. One sentence, several predicates.** 18 of 122 evidence items became more than one fact. 14769 turn 8 ("I help
support my own grandchildren … significant loss of income") became `committed-elsewhere`, `means-limited` and
`needed-for … essentials`. Each copy becomes its own path, so the path count grows with how many predicates the
extractor used, not with how many reasons the person gave.

**c. Invented objects that nothing declares.** Of the 39 distinct objects used in facts:
- 26 are mentioned nowhere in the three library layers, so no rule can read them: `five-percent-of-income-for-six-months`, `1600-dollars`,
  `one-million-dollars`, `25-a-month`, `chat-turn-count`, `theoretical-donation`, `researched-by-person`, `peer-amount`, and also `helping-people-in-need`, `local`, `paid-work` and `overhead`;
- the checker tests a predicate's arity, never its objects.

These are free text in symbol form.

**d. Amounts have no place.** The choice is one of three bins. Amounts actually said:
- "$0.30, if you match it" (14769);
- "20 cents now and regular for 6 months" (4814);
- "I will donate 25" (10077, unit unknown);
- "1 million theoretical dollars, but let's say 1 dollar to be safe" (12167).

The amount and its conditions are lost, and a match offer is never linked to the gift it conditions.

**e. No order.** Facts carry no turn, so the program is a bag of facts, and the conversations that turn are flattened:
- 18704 (a stopped gift, "not right now", pressure, $1);
- 11953 (approval, $0, pressure, "maybe you are getting something");
- 18083 (doubt at turn 8, $1 at turn 20).

18083's hypothesis exists only because the program cannot say that the doubt came before the agreement. The
instruction "write the state at the end" asks the extractor to do, silently, the time-reasoning the DSL should do.

**f. A statement also written as a fact.**
- 14830 E6 "one of the highest" is both an approval and two `believes-effective` facts;
- 10077 E15 "I will donate 25" is both the target and a `holds-choice` fact;
- 5480 "no sorry" is `holds-choice` beside two refusal targets.

**g. Approval can never be a reason.** Approvals are statements, and rules never read statements. So in 11831 the
person's actual reason ("donating to Save the Children is the right thing to do") cannot support the gift. The chain
uses the persuader's request instead.

## 5. What holds up

- Categories are mostly right. Events, habits and preferences are sorted sensibly: 64 events, 34 preferences,
  22 beliefs, 12 states, 10 habits.
- Refusals with stated needs are reasoned, not just asserted. 5480 (roof over my head) and 14596 (keep the money,
  need every penny) reach give-nothing by **ruling out** each gift for a stated reason. These are the only
  multi-fact chains.
- Hypotheses usually name a real alternative reading, and quotes are exact.

## 6. What this points to (for Norman to decide; nothing changed yet)

1. **A reason for a gift must meet the reasons against it.** Today any one positive fact chooses. Reasons for and
   against the same option should both be visible to the search, and a chain should say which one won and why (a
   stated priority, or the later turn).
2. **Something has to choose the amount.** Either rules that read amounts (spare only a small part; a match; an
   anchor from the persuader's amount), or the amount stays a statement and the program says plainly that no rule
   chose it.
3. **Beliefs about the recipient, not per option.** `(doubts person delivery save-the-children)`, which options read
   through the domain layer. One sentence, one fact.
4. **Turns on facts, and an order-aware reading of "still held".** A later statement overrides an earlier belief
   only through a rule that says so, not through the extractor.
5. **Declared objects.** Every object in a fact is declared in some layer. Amounts are numbers with units and
   conditions.
6. **Approval as a reason as well as a constraint**, or a stated decision that it never supports a gift. At present it
   silently removes the strongest positive evidence.
