# Working inventory v0.2: complete reading of the first two chapters

This pass reads the complete first chapter of *Decision Quality* and of *Thinking and Deciding*,
fourth edition. The purpose is to discover what their meanings and problems require from the DSL,
independently of the current grammar. It follows [Foundation v1.0](../../../../FOUNDATION-v1.0.md)
and retains the fixed local source set. [v0.1](../v0.1/INVENTORY.md) remains unchanged.

**Added:** 36 candidate concept requirements and 38 problem records. The working inventory now
contains **53 concept candidates and 68 problem records**. These are discovery counts, not coverage
scores. The 26 inherited family labels remain navigation aids, not the acceptance denominator.

All 42 source files still map to 76 reading units. Two units now have a full reading/discovery pass,
two have selected passages checked, 24 have existing seeds only, and 48 have not been started for
this inventory. No unit has a final completeness claim. All DSL evaluation verdicts remain unset.

## What the full reading adds

**Goals affect what evidence means.** Baron's car example gives the same size evidence opposite
roles under safety and mileage goals. His process account allows new goals, evidence, and options
to emerge and inference to be revisited. A representation that stores one fixed score per fact or
requires a single fixed sequence would need justification against these accounts. This is a
requirement to investigate, not a finding that the current grammar fails it. See `TD4-C009`–`C011`
and `TD-P15`–`P17` in the linked records.

**Represented reasoning includes mistaken accounts and incomplete accounts.** The expense-account
executive reaches a compromise after considering moral rules, corporate interests, loyalty, and
self-protection. The physics examples instead preserve students' mistaken answers and the authors'
comparison models. The rooftop anecdote explicitly leaves its psychological explanation open.
Silently correcting every answer or assigning a hidden theory to every response would lose source
meaning. See `TD-P17` and `TD-P32`–`P38`.

**A correct result does not establish the right operation.** Four area examples fit both the
intended multiplication rule and a student's additive rule. The fifth distinguishes them. Rotated
figures and the A/B figure contrasts also test where transfer is warranted. These cases make
operation applicability, preserved quantities, and evidence for a rule concrete. See `TD-P30`
and `TD-P39`.

**A quality appraisal needs its own attribution and evidence.** Carl's surgery story adds accepted
risk, readiness, scheduling, reassurance, and later survival. His self-appraisal is not an
independent six-requirement assessment. The R&D and texting examples further separate permitting
bad outcomes from endorsing poor choices. See `DQ-P09`–`P12`.

Sources for this pass: [Decision Quality EPUB](<../../Decision Quality/Decision Quality (Carl Spetzler, Hannah Winter etc.).epub>),
chapter 1, `index_split_008.html`; [Baron fourth edition](<../../Thinking and Deciding/thinking-and-deciding-fourth-edition.pdf>),
printed pp. 5–30 / PDF pp. 21–46. The JSON records give narrower passage locations.

## Different obligations for different source problems

| Example | What the source supplies | Obligation to preserve for later evaluation |
|---|---|---|
| Expense-account dilemma, `TD-P17` | Reasons, evolving alternatives, and a composite final choice | Reproduce the source-supported reasoning and choice without inventing utility weights |
| Divisibility puzzle, `TD-P21` | A general question and hints, without a complete proof | Supply a justified solution when evaluating the problem; label the derivation as a solution, not extracted reasoning |
| Rooftop anecdote, `TD-P37` | Behavior and two possible explanations | Preserve the unresolved explanation; do not claim recovery of the actual mental process |
| Matchstick task, `TD-P41` | Diagram, constraints, and problematic solution wording | Preserve the task and source issue; distinguish an independently derived solution from literal replay |
| Pencil explanation, `TD-P44` | Several feature-purpose arguments and open prompts | Retain supplied arguments and leave the uncompleted prompts explicit |

## Source issues found

These findings come from inspecting the original pages. They remain source questions, not DSL
coverage failures. Full records and dispositions are in [the reading review](READING-REVIEW.json).

- **Area-formula domain — printed p. 25, PDF p. 41.** The book presents
  `(b − h) / (1/h − 1/b)` as an obscure rewrite of `b × h`. Our algebraic check shows that cancellation
  requires nonzero `b` and `h` and `b ≠ h`; the original quotient is undefined when `b = h`. The text
  does not state that restriction. The inventory preserves the printed formula and identifies the
  qualification as reviewer analysis.
- **Matchstick placement — the same page.** The written suggestion puts a new square “on top” of
  the second square while describing its top as sharing the second square's bottom. The two
  descriptions suggest different placements. The initial diagram and three-move constraint are
  retained; no corrected sequence is substituted for the source.

## New concept candidates

Every candidate includes source provenance, a proposed framework meaning, operation inputs and
result meaning, applicability, and an authored contrast in [CONCEPTS.json](CONCEPTS.json). None is
a mandatory new keyword, accepted semantic object, or implemented operation.

| ID | Meaning to preserve |
|---|---|
| DQ-C005 | Satisficing and optimizing use different stopping standards |
| DQ-C006 | Omitting alternatives differs from comparing considered alternatives badly |
| DQ-C007 | Neglected uncertainty is an appraisal of information handling |
| DQ-C008 | Selective evidence search differs from evidence reliability |
| DQ-C009 | Consensus and confidence do not certify decision quality |
| DQ-C010 | Benefit claims require a baseline, qualification, and cost context |
| DQ-C011 | Learning decision skills differs from merely observing outcomes |
| DQ-C012 | Choice, implementation, and external events have distinct roles |
| DQ-C013 | Accepted risk, commitment, and reassurance can coexist |
| DQ-C014 | Permitting failure differs from permitting poor decisions |
| TD4-C005 | Judgment may concern an action, belief, or personal goal |
| TD4-C006 | An action or belief is not always the result of deliberation |
| TD4-C007 | Goals can be graded and concern other people |
| TD4-C008 | Belief strength and the threshold for acting are distinct |
| TD4-C009 | Goals determine the relevance and sign of evidence |
| TD4-C010 | Search and inference can interleave and resume |
| TD4-C011 | Subgoals and plans connect distinct episodes of thinking |
| TD4-C012 | Search has sources and may transform what it retrieves |
| TD4-C013 | Arguments, scenarios, and competing possibilities can serve as evidence |
| TD4-C014 | Evidence search does not control the evidence obtained |
| TD4-C015 | An action may trade immediate reward against learning |
| TD4-C016 | A rule for finding evidence is not itself case evidence |
| TD4-C017 | Analogy requires a mapping and a justified adaptation |
| TD4-C018 | A theory revision can change concepts, relations, and explanatory scope |
| TD4-C019 | A response does not establish a pre-existing theory |
| TD4-C020 | Model correctness and decision benefit are separate appraisals |
| TD4-C021 | A beneficial effect does not explain why a belief persists |
| TD4-C022 | Understanding requires both appropriate transfer and refusal of inappropriate transfer |
| TD4-C023 | Agreement on examples does not identify the correct rule |
| TD4-C024 | Algebraic equivalence needs a domain of definition |
| TD4-C025 | Transformations must preserve the quantities and constraints that justify them |
| TD4-C026 | Understanding links structure, purpose, and supporting arguments |
| TD4-C027 | A meaningful label is distinct from internal structure useful for recall |
| TD4-C028 | Understanding and evidence standards are relative to purposes and alternatives |
| TD4-C029 | A normative appraisal needs an attributed goal-based standard |
| TD4-C030 | A true belief and knowledge supported by evidence are different claims |

## New source problem records

The [problem records](PROBLEMS.json) contain the source givens, reasoning, conclusions, unknowns,
and meaning checks. They include sparse explanatory examples as well as fuller narratives and
exercises. Their equal presence in this register does not imply equal complexity or evidential value.
The course-choice record `TD-P04` is also updated with the following contextual analysis; it is
not counted as a new problem.

| ID | Source question or example |
|---|---|
| DQ-P09 | Carl’s surgery decision, accepted risk, and later outcome |
| DQ-P10 | Does arriving safely justify texting while driving? |
| DQ-P11 | External shocks and implementation can separate decision quality from results |
| DQ-P12 | Why can an R&D policy allow failure and favor early stopping? |
| DQ-P13 | A decision maker challenges an advisor’s claim of poor decision quality |
| TD-P13 | Carrying, buying, or supplying an umbrella under a rain belief |
| TD-P14 | A career goal guides later education decisions |
| TD-P15 | Apartment search discovers safety as a goal and locks as a subgoal |
| TD-P16 | A car’s size has opposite evaluative roles under safety and mileage goals |
| TD-P17 | The executive’s expense-account compromise |
| TD-P18 | A diagnostic inquiry cannot demand evidence that confirms its hypothesis |
| TD-P19 | Experiment and observation support the reported bacterial explanation |
| TD-P20 | Reflection searches for support and counterexamples to a proposed rule |
| TD-P21 | Why are repeated three-digit-block numbers divisible by thirteen? |
| TD-P22 | Predict a graduate applicant’s success by analogy with a prior student |
| TD-P23 | Repeat a rewarding action or experiment to learn a better one? |
| TD-P24 | Learning that a skill is admired can generate a personal goal |
| TD-P25 | Protect the walls or teach the child not to scribble? |
| TD-P26 | Does recalling ducks settle whether a goose can quack? |
| TD-P27 | The rocket analogy for evaporation preserves some relations and misleads about others |
| TD-P28 | Historical analogies permit competing lessons and different degrees of similarity |
| TD-P29 | Relational analogy differs from matching appearance or unrelated features |
| TD-P30 | When should a rectangle-area method transfer to another figure? |
| TD-P31 | Children accommodate astronomy instruction without abandoning prior assumptions |
| TD-P32 | Forces on a rising coin after it leaves the hand |
| TD-P33 | Forces on a swinging pendulum bob |
| TD-P34 | Trajectory after a ball exits a curved tube |
| TD-P35 | What happens when the supports under two suspended bars are removed? |
| TD-P36 | The ball rolling off a table: delayed drop versus a changing trajectory |
| TD-P37 | The rooftop fall leaves the cause of the error unresolved |
| TD-P38 | Thermostat theories, conflicting household policies, and causal limits |
| TD-P39 | Two area rules agree on four examples and diverge on the fifth |
| TD-P40 | An obscure area formula has an unstated domain restriction |
| TD-P41 | Make five matchstick squares into four by moving three sticks |
| TD-P42 | Does a semantic label or internal pattern improve recall of a number? |
| TD-P43 | Why regroup instead of writing 15 plus 17 as 2,12? |
| TD-P44 | Explain and improve a pencil through structure, purpose, and arguments |
| TD-P45 | A source-proposed counterexample challenges a generalization about political change |

## Reading record and remaining work

The DQ pass includes its entire chapter member, sidebar, key points, and four endnotes. It has no
embedded images. The Baron pass includes every page in the registered chapter span, including the
blank final page, with seven PDF pages inspected visually for diagrams, the numeric table, the
formula, and digit-string line wrapping. The [reading review](READING-REVIEW.json) maps every
chapter section to candidates or an explicit disposition. Citations do not introduce new sources.

This is a complete reading pass and a **provisional inventory**, reviewed by the same assistant.
It still needs review for omitted concepts/problems, requirement granularity, case fidelity, and
cross-source overlap. No “complete coverage” or independent-review claim follows from reading the
whole chapter. Source uncertainties remain visible rather than being counted as DSL defects.

The next continuation is to review these two candidate inventories and proceed to chapter 2 in
both books, while also scheduling the remaining local sources. The full source set remains the
boundary. [SOURCES.json](SOURCES.json) records progress for every reading unit.

The [manifest](MANIFEST.json) pins this draft's inputs and outputs. The [checks](CHECKS.json)
verify source locators, record references, local links, and preservation. Foundation v1.0, inventory
v0.1, the literature files, and all experiments, notebooks, data, and runtime files are unchanged.
No experiment, DSL program, or LLM back-translation evaluation was run for this pass.
