# functional-v0.4: chains of content, one agent per step, Claude as manager

2026-09-29. Norman, on functional-v0.3's general-v10:

> There should not use anything like "reason for", or "reason against". Claude should extract different kinds of
> facts/beliefs/preferences, then the program will search a logical chain. Create one agent for each task, then let
> Claude manage them and decide what to select when there is conflict or ambiguity.

His answers to two follow-up questions:
- the agents are split **by pipeline step**;
- conflicts between chains are settled **first by the person's statement, then by Claude**.

## 1. The library: conclusions say what they mean (general-v11)

v10 turned every fact into `reason-for` or `reason-against` and weighed them. v11 removes that layer. Every derived
conclusion has content:

| kind of rule | reads (kind of case knowledge) | concludes |
|---|---|---|
| what the person can pay | states: needed for essentials, nothing to spare, limited means, committed elsewhere | `not-free`, `ruled-out` (cannot pay), `affordable` |
| what goal they want served | preferences (values, moved by the need, duty, interest), habits and events (gave before) | `wants-served` |
| what the options are to them | beliefs (believes it works), events (a named request, a match offer, others giving, a peer taking it) | `serves-a-want`, `believed-to-work`, `asked-for`, `would-be-matched`, `others-give-to`, `a-peer-takes` |
| what they will not take | beliefs (doubt, distrust, covered, small is enough), preferences (keep the money, not now, a requirement) | `will-not-take` |
| the choice | only derived conclusions | `serve-a-wanted-goal`, `…-by-what-works` (a preference and a belief), `double-a-wanted-gift`, `join-others-in-a-wanted-goal`, `do-what-is-asked`, `do-as-a-peer-does`, `the-one-they-would-take` |

Only a limit (cannot pay) blocks a choice. Everything else leads to a choice of its own. So a chain to $1 ("wants
children helped → it serves that → affordable → take it") and a chain to nothing ("not right now → will not take $1;
cannot pay $2 → will not take it → the one they would take is nothing") can both hold. No rule decides between
them.

The runtime (`lib/representation/functional-v0.4`) adds one condition, `(all-others ?o PRED)`: every option other
than ?o has PRED. That is how "the one they would take" is written without a weighing layer. `(later A B)` from v0.3
stays in the runtime, but no rule in v11 uses it. 35 conformance tests pass.

## 2. The pipeline: one agent per step, and a manager

| step | agent (`.claude/agents/`) | sees the library? | writes |
|---|---|---|---|
| 1–2 evidence matrix | `decision-evidence` | no | `data/evidence/` |
| 3 functional spec | `decision-function` | no | `data/functions/` |
| 4 case knowledge | `decision-case-knowledge` | yes | `data/case/` |
| 6 search | runtime | — | `data/<library>/results.jsonl` |
| 7 chains against the words | `decision-trace-review` | yes | `data/review/` |

Each agent reports what it could not decide, and never fixes another step's record. Claude, as manager, decides
these, and each decision is one line in `decisions.jsonl` (`id`, `step`, `question`, `options`, `chosen`, `why`). A
decision either accepts a record, or sends an item back to its step for one revision. For conflicts between chains,
it picks one or leaves the case open. The manager's decisions are case judgements and never enter the library.

## 3. First run: pilot 02's 20 conversations, every step afresh (no outcome read)

`learning/notebooks/decision-dsl/functional-v0.4-agents-pilot-02/`. Twelve agent runs (4 steps × 3 batches), with 5
revisions sent back. The manager made **89 decisions** (`decisions.jsonl`): 23 on evidence, 11 on functions, 21 on
case knowledge, 14 on the review, and 20 on which chain explains each person.

**18704, as the manager sees it:**

| turn | words | chain |
|---|---|---|
| 8 | "I have that for monthly donation with them but I cancelled it … save money for my baby" | past gift → wants children abroad helped |
| 10 | "Maybe, not right now." | not now → will not take either gift → **nothing** (contradicts the statement: fails) |
| 11 | persuader: "Are you sure even the little amount could help?" | asked for a little → affordable → **$1** |
| 12 | "okay lets do $1." | statement |
| 15 | persuader: "I will match your donate" | match chains: an event after the choice, so they cannot have led to it |

Selected: the request at turn 11. No rule weighed it against the deferral. The deferral's chain failed on the
statement, and the order of the words is recorded in the decision.

**The manager's verdicts on the 20 people:**

| verdict | n | cases |
|---|---|---|
| explained, the chain rests on words said before the choice | 12 | 3771, 4405, 5480, 11831, 11933, 12167, 14596, 14769, 15308, 17913, 18311, 18704 |
| … and the chain itself picks the amount | 6 of the 12 | 5480, 12167, 14596, 15308, 18311, 18704 |
| explained only under a reading the words leave open | 3 | 8302, 14830, 16955 |
| unexplained | 3 | 4814 (only an approval to go on), 11953 (suspicion of the asker: library gap), 18083 (its only chain rests on an event after the choice) |
| out of scope | 2 | 10077 (the statement is not about this task), 19552 (no request) |

The runtime's own counts are different (18 of 19 explained, 14 without a hypothesis). The manager set aside chains
that rest on three things:
- the statement's own words;
- a refusal split into a fact;
- events after the choice.

**What the review found, and what changed because of it:**

| finding | fix |
|---|---|
| the same fact written twice, both times as a hypothesis, showed no assumption | runtime: a chain assumes every hypothesis stating a fact it uses (test 37) |
| chains rested on words from the statement itself | runtime: `from_a_statement`, left out of the prediction (test 38) |
| "after the choice" was counted from the last statement | runtime: from the first statement of the binding choice. Only **events** after it are `said_after_the_choice`; other kinds are `voiced_after_the_choice`, because a state or preference may be voiced after it but held before (test 34) |
| a chain from a named request showed the other amount as open; copies of one belief made the amounts look separated | runtime: `open_with` compares what each chain says, and counts copies of one sentence once |
| 8+ hypothesis copies exceeded the limit | runtime: copies of one sentence (same words, same predicate) are one reading (test 36) |
| a withdrawn doubt written as a belief; a refusal split into a fact | agent `decision-case-knowledge`: two new rules |

38 conformance tests pass.

**Library candidates (not released; for Norman's review):**
- **Taking the amount someone present names:** 15308 (.40), 4405 (.50), 12167 ("a buck"), 18083 ("$1 to $2"). This is
  the rule that would pick amounts; the want chains cannot.
- **Suspicion that the asker gains → will not take it:** 11953, and 12167 in pilot 02.
- **Beliefs about the recipient, not per option:** copies in 7 decisions.
- **Giving to one kind does not mean wanting a sibling kind served,** when the person contrasts them (16955, 18311).
- **Predicate gaps that recur:**
  - the person believes the payment is 30 cents (14830, 17486);
  - a regular gift that was stopped (18704, 8302);
  - the pay is too low for the work (14596, 8302).
