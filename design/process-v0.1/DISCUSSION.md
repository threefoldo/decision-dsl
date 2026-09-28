# Design discussion: roles, identifiability, and discriminating probes

2026-09-27 · companion to [DESIGN.md](DESIGN.md). DESIGN.md is part of process test 01's frozen record, so it is not
edited. This document records two considerations raised after tests 01 and 02 (from a discussion with ChatGPT about
Anderson & Adolphs, *The Neuroscience of Emotion*, chapters 1–4). For each point it adds what our own tests
already show, and where the point needs care.

## 1. Three roles, not one

```text
natural evidence ──► LLM ──► candidate program(s) ──► DSL runtime ──► prediction + trace ──► compare with evidence
                      ▲                                                                            │
                      └──────────────────────── revise ◄──── validation / probing ◄─────────────────┘
```

| Role | Does | Does not |
|---|---|---|
| **LLM: model builder** | proposes the content of a candidate process from the evidence: what is compared, what counts as a concern, which rule applies | decide whether its proposal is right |
| **DecisionDSL: representation language** | states the proposed process exactly enough to run | discover `affordability-concern` or decide that a price is compared with an expected price. That content comes from the LLM |
| **Runtime: experiment engine** | runs, traces, lets a fact be changed, compares candidates | claim the program is what the person did |

**Consequence for the Anderson & Adolphs reading.** The book offers no primitives to put into the DSL. It offers a
method for constraining hidden-state hypotheses when the hidden process is unknown. So persistence, scalability,
generalization and intervention are **not properties of the DSL**. They are **ways to test the candidate programs an
LLM proposes**. This agrees with the earlier review: a probe that changes a variable inside the program tests only
the program.

**Restated goal.** Not "build a computational model of human decision making", but:

> Build an executable representation language in which an LLM can express hypotheses about human decision
> processes, so those hypotheses can be executed, inspected, manipulated and tested against evidence.

This separates the project from cognitive architectures such as ACT-R. Those claim that cognition works by
particular mechanisms. DecisionDSL claims only that a particular decision may be explained by a process P, gives P
an executable form, and tests P.

**The open design question moves.** It was "what decision content should the DSL contain?" It becomes: **what
minimal primitives let an LLM express a wide enough range of process hypotheses, without writing one decision
theory into the language?**

**How this meets Foundation v2.4 and grammar v0.4.** In v0.4 a program may not invent rules or readings; it only
combines library entries that carry a source. The role split keeps that rule and says where new content enters: the
LLM proposes rules and readings **to the library**, each with a source, and each fixed before the outcomes it is
tested on. That is how rule H2 entered `everyday-v5` in test 01. The program stays a combination; the proposal is
recorded and reviewable. The DSL fragment in the discussion (`observe`, `activate … #:when`, `retrieve`) is an
illustration of that division, not v0.4 syntax.

## 2. Behavioural equivalence is not process equivalence

Emotion research observes a hidden state through several fairly independent windows: behaviour, self-report,
physiology and neural activity. A decision process usually has behaviour and a verbal report, and nothing
independent of them. Self-report is **evidence about** the process, not the process. Anderson & Adolphs treat
subjective report the same way for emotion.

**Example.** A = \$30, B = \$50; the person chooses A and says "A is cheaper". Three programs reproduce this:
- P1: compare prices, choose the lower;
- P2: budget \$35; A affordable, B not; choose A;
- P3: A was already preferred; the price only supports it; "cheaper" is said afterwards.

All three give A. So an LLM producing *a* program that reproduces the choice has not recovered the person's
process. This is non-identifiability, and a stronger LLM does not remove it.

**What our runs already show:**
- **Several candidates reach the same choice.**
  - Cheap car: 2 of 3 candidates reach the compact, by different readings of "cheap".
  - Batch-02 sample 08: 3 of 3 rules give *pretty well satisfied*.
  - `explain` reports all of them, and labels which one the prediction used. It does not claim one is the person's
    process.
- **Words are not the process.** In test 01, "I will happily donate my whole payment for this task. :)" was followed
  by no donation. Firm promises were kept 58% of the time, the base rate.

## 3. From observing to intervening: find the input where candidates disagree

We cannot observe the brain, but we can change the **decision environment**, meaning the information and options,
and observe the choice:

```text
LLM ──► P1, P2, P3 ──► run all on many inputs ──► find x* where they disagree ──► ask the person x*
  ▲                                                                                   │
  └────────────────────────── eliminate / revise ◄─── observe the answer ◄─────────────┘
```

In the example:
- A = \$40, B = \$50: P1 and P3 predict A; P2 predicts neither. This separates P2.
- A = \$30, B = \$25: P1 and P2 predict B; P3 may predict A. This separates P3.

This is where executability pays. Prose cannot be searched for the input on which two explanations disagree. With
programs, a search can look for the x* where `run(P1, x)`, `run(P2, x)` and `run(P3, x)` differ most. The value of
an executable program is not that it simulates a person. It is that **competing explanations can be set against each
other**.

**The claim stays bounded.** If only P1 survives many probes, the claim is: *P1 is the best-supported process-level
model that the observations and interventions so far cannot rule out.* In Marr's terms, the DSL works at the
algorithmic level: something between behaviour and neural implementation, precise enough to be code. It does not
claim to recover the implementation, and one algorithm can have many implementations.

**The next research question:** without neural ground truth, when are two decision programs behaviourally
distinguishable, and how many interventions does it take to tell them apart? This connects to system
identification, active learning, experimental design and program synthesis.

## 4. What-if hypotheses verify the representation (Norman, 2026-09-27)

The LLM generates the DSL program, and it also generates **what-if hypotheses**: statements of what its account
predicts if a fact were different. The **DSL grammar only describes a decision, and the runtime only executes it**.
What-if is outside the grammar's scope; the LLM (or Claude) does it:
1. take the program;
2. change one fact, for example `(money-worry yes)` to `(money-worry no)`;
3. state what its account expects;
4. ask the runtime to execute the changed program;
5. compare.

The same division holds for finding x\*. The LLM varies the inputs, the runtime runs P1–P3 on each, and the LLM looks
for where their answers differ. Because the DSL is responsible for representation and execution, these hypotheses
also verify the DSL.

**Example: persuadee 4365.** The LLM's account: a firm but uninformed promise, an open money worry and a deferred
action lead to giving nothing.

| What-if, stated by the LLM | LLM expects | Runtime executes the changed program | |
|---|---|---|---|
| as observed | give nothing | give nothing | ✓ |
| no money worry | donate | donate | ✓ |
| understood the ask | donate | give nothing | ✗ |
| promise tentative | give nothing | give nothing | ✓ |

A disagreement has one of three causes:
1. **translation error:** the program was written wrong;
2. **expressiveness gap:** the DSL could not describe what the account needs. This is a finding about the grammar;
3. **ambiguous account:** the prose admits more than one program.

This separates two checks:

| Check | Question | Needs the person's outcome? |
|---|---|---|
| **representation** (what-ifs) | does the executed program behave as the account says it should? | no |
| **evidence** (prediction, discriminating inputs) | does the account match what the person did? | yes |

It also settles section 1's note that changing a fact and re-running "tests only the program". For the
representation check, testing the program is exactly the point: it is evidence about the DSL, not about the person.

**Conditions:**
- **Expectations come first.** The LLM states what it expects under each what-if before the changed program is
  executed, so agreement is not guaranteed.
- **No grammar construct for what-if, intervention or comparison.** A changed program is just another program
  describing a decision; the runtime executes it like any other.
- **Measurable at scale.** The representation check needs no outcomes, so it can run on every conversation.

**The process is the execution (Norman, 2026-09-27).** A program does not state process steps. It describes the
decision: facts with their evidence, options, and the rules, readings and groups in its search space. Running it
**is** the process: the runtime searches for a combination, a path from the source facts through library rules to
the conclusion. This is Foundation v2.4's "search under uncertainty", and v0.4's `explain` already does it. So:
- **rival accounts are paths through one program,** not separate programs;
- **a what-if changes a fact and runs the search again;**
- **a discriminating input x\*** is a change after which the paths reaching the observed choice differ;
- **grammar v0.4's rule stands,** that programs only combine library entries. New rules enter the library,
  labelled illustrative until tested.

Illustration: persuadee 4365, three illustrative rules, grammar v0.4 unchanged:

| Question | Paths found |
|---|---|
| what reaches *give nothing* (observed)? | 2: money worry overrides an uninformed promise (understood the ask = no, money worry = yes); a deferred action is not taken (action deferred = yes) |
| what reaches *donate*? | 1: keep a stated promise (promise = firm) |
| what-if: no money worry | *give nothing* still reached, only by the deferred-action path |
| what-if: no money worry, no deferral | no path to *give nothing* |

## 5. The pipeline: what Claude extracts, and how Claude translates (Norman, 2026-09-28)

This sets the boundary between Claude and the DSL. Claude extracts a decision from text and turns it into a DSL
program. There are two things Claude produces on the way: **functional evidence** (what happened, and what role
each part played in the decision) and a **computational interpretation** (which facts and library rules carry out
each role). The DSL starts at execution.

| Step | Who | Produces |
|---|---|---|
| 1. Collect all available evidence | Claude | the source text, the task, the options |
| 2. Extract the Function Evidence Matrix | Claude | evidence items `E1…`, each with its type and exact words; every type checked, and a missing type written `unknown` |
| 3. Produce the Functional Specification | Claude | functions `F1…`: what each does in the decision (inputs, what it favours or blocks), each citing `E` ids; no weights, no order unless the evidence gives one |
| 4. Map every function to computational operations | Claude | for each `F`: the facts and library rules that implement it, or a named gap |
| 5. Generate the DecisionDSL program | Claude | a grammar-v0.4 program; each fact traces to an `F` |
| 6. Execute | runtime | the prediction, and the paths the search finds to each option |
| 7. Compare the execution trace with the original evidence | Claude | every fact on every path traced back to `F` and `E`; assumptions and gaps counted |

Under grammar v0.4, "computational operations" in step 4 means **choosing library entries and filling in facts**.
A program still only combines library entries, and the grammar does not change. When no entry fits a function, the
gap is recorded. Claude may propose a new illustrative rule to the library, but not inside a frozen test.

**Evidence types checked in step 2.** Task (options, what is asked, constraints); behaviour (what the person did,
including asking for information); verbal (promises, stated goals, constraints, preferences, explanations,
confidence); order (what came first, what was revisited, reversals); context; interventions (what changed the
person's situation, and how they responded); cross-case (other decisions by the same person); exceptions (where an
apparent regularity did not hold). What the person says is evidence **about** a function, not the computation.

**Example: persuadee 4365** (conversation from test 01; library `donation-illustrative-v1`; program actually run).

Step 2: matrix, from the persuadee's turns.

| E | Turn | Type | Exact words |
|---|---|---|---|
| E1 | 1–2 | behaviour: asks for information | "Do you have any more information about the organization" |
| E2 | 4 | verbal: constraint | "as I have bills to pay" |
| E3 | 4 | verbal: misunderstanding | "My pay? As in my weekly paycheck?" |
| E4 | 5 | verbal: promise | "I will happily donate my whole payment for this task. :)" |
| E5 | 6 | verbal: feeling | "I am so grateful there is a way for me to help financially!!!" |
| E6 | 9 | verbal: moves an action later | "You can send me the information with the email you have on file for me." |
| — | 4→5 | order / intervention | the promise follows the persuader's reply to E3, and comes after the constraint E2 |
| — | — | cross-case, exceptions | `unknown`: one conversation |

Step 3: functional specification.
- **F1 commit** [E4, E5]: the promise binds the person to give the whole task payment. Favours *donate*.
- **F2 money constraint** [E2]: needing the pay for bills limits giving. Favours *give nothing*. Whether F1
  overrides F2 is not settled by the evidence: the promise came after the constraint was stated, but nothing says
  the constraint went away.
- **F3 misunderstanding** [E3, E4]: resolved. E4 says "for this task", so by turn 5 the ask was understood. No role.
- **F4 postponement** [E6], a hypothesis: the action moves outside the conversation. Favours *give nothing*. E6
  could also be a request for a receipt.

Step 4: computational interpretation.

| F | Fact | Rule | Gap |
|---|---|---|---|
| F1 | `stated-amount unstated`; `enthusiasm high` (E5) | `enthusiasm-predicts-donation` | **vocabulary:** "whole payment" is a commitment, but the vocabulary's `specific` requires a dollar figure, so `commit-to-explicit-amount` cannot carry the promise |
| F2 | `money-worry expressed` (E2) | `financial-strain-blocks-giving` | the F1–F2 precedence has no rule |
| F3 | — | — | none needed |
| F4 | `deferred-to-future yes` (E6) | `deferral-means-no` | — |

Steps 6–7: the search, and the trace compared with the evidence.

| Path | Reaches | Facts used | Traces to |
|---|---|---|---|
| `financial-strain-blocks-giving` (predicted, tried first) | give nothing | money-worry = expressed | F2 ← E2 |
| `deferral-means-no` | give nothing | deferred-to-future = yes | F4 ← E6, a hypothesis |
| `amount-trumps-worry` | give nothing | stated-amount = unstated, money-worry = expressed | **F1 through the vocabulary gap** ← E4 |
| `enthusiasm-predicts-donation` | donate | enthusiasm = high | F1 ← E5 |
| `side-with-the-group` | donate | the corpus rate | no F |

Step 7 shows two things the prediction alone does not:
- One of the three paths to *give nothing* runs through the vocabulary gap. The person promised the whole payment,
  and the program records that as "no amount stated".
- The person's most explicit statement, the promise, has no rule of its own.

## Where this needs care, from what we have

1. **Our datasets are fixed; we cannot ask x\*.** The loop above needs new answers from the same person. Existing data
   allow a weaker version, using within-person variation already recorded as the probes:
   - IPIP: 50 statements per person, as in test 02;
   - card decks: 100 trials per person;
   - Psych-101 experiments with varied amounts or assigned conditions.

   Here the search for x\* becomes **choosing, among the recorded items, the ones on which the candidates disagree**,
   and scoring the candidates only on those. Asking new questions needs data collection, a separate decision.
2. **Disagreement needs rival programs.** Test 02 compared one LLM hypothesis (the related statement) with a baseline
   (the country group). The loop needs the LLM to propose **several** processes per person. Test 02's two reading runs
   already chose different partners for 16 of 50 statements, which gives a natural pair of rivals.
3. **Each probe answer is itself noisy.** People answer the same question differently on different occasions.
   Eliminating a program on one disagreeing answer will eliminate true programs. Elimination should be by weight of
   evidence over several probes, with the noise rate estimated. For example, test 02's same-meaning pairs match
   exactly only 47% of the time.
4. **The candidate set must be fixed before the probes are scored.** If the LLM revises the programs after seeing
   the probe answers, the loop fits the data, as in the `(is o suv)` probe. Each round is proposed, then frozen, then
   scored, as in tests 01–02.
5. **Population-level versus person-level.** Tests 01–02 tested one hypothesis across many people. The loop tests
   many hypotheses within one person. Both are needed. A process that wins for each person but differs from person
   to person has to be reported that way, not averaged into one.

## A small next test, if taken up

Within-person discrimination on IPIP, with test 02's readings and no new data collection. It must use a **fresh
sample of respondents**, because test 02's hidden answers have already been read:

1. For each respondent, take two rival programs: partners from reading run 1 against partners from run 2, restricted
   to statements where the runs chose different partners.
2. **Probes:** only the hidden items on which the two programs predict different answers. The others carry no
   information.
3. Score each program on those items. Report, per respondent, which survives, and how often the winner differs from
   person to person.

The candidate programs and the probe items are fixed before the hidden answers are read.
