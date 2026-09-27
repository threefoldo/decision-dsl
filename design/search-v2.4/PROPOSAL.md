# A first design for reasoning by search

**Design draft 0.2 · 2026-09-26 · based on Foundation v2.4.**

This is a proposal about the goal and the meaning of the design. It introduces no grammar,
runtime changes, new admitted rules, or experiment results. Its clarifications are proposals for
review, not amendments to the adopted [foundation](../../FOUNDATION-v2.4.md).

The [notebook review](NOTEBOOK-REVIEW.md) records what the three search examples demonstrate,
which assumptions they make, and how earlier design work informs this proposal.
The [dataset contract](DATASET-CONTRACT.md) reviews this design against the local data and the
existing verification batch. It specifies the first milestone: executable programs on real source
episodes across the required dataset profiles. The three illustrations alone cannot satisfy it.

## 1. The goal

Given a decision described in text, its context, and an observed choice, construct **one plausible
reasoning path** using available information, existing conceptual meanings and rules, and supplied
personal preferences. Show how that path connects the context to the choice, what interpretations
it depends on, and where the explanation remains uncertain.

The contribution is constrained composition: choosing which available meanings and rules to use,
binding them to relevant information, and connecting their results. “Cheap” can acquire a
case-specific interpretation through an existing relation to a reference price. Neither that
relation nor a convenient reference value may be invented to reach the answer.

The first design should make three things inspectable:

- **What was supplied:** the person's words, circumstances, options, preferences and background information.
- **What was proposed:** which available interpretations and reasoning rules could explain the choice.
- **What follows:** intermediate assessments, reasons for excluding or preferring alternatives, and the result.

Several paths may explain the same choice. A matching path is a provisional explanation, with
its assumptions visible. It does not identify the person's actual thoughts or prove that the
choice was best. Descriptive rules can express a person's bias as well as a normative procedure;
their purpose must be declared.

The design preserves the earlier goals of compression, reusable meanings, and transparent,
revisable reasoning. A short path can invoke shared definitions while retaining a detailed account
of its consequences. Purely numerical problems remain outside the project's main purpose; ordinary
arithmetic can support a path whose difficult part is choosing the applicable meanings and rules.

**Dataset support is a first-step requirement.** The design must accommodate the narrative and
dialogue sources identified in the local review, and the Psych-101, GSS and IPIP cases already used
in batch 01. A numeric answer does not exclude a case with uncertain conceptual meanings or rule
use. Support means an executable account with observable dependencies and a check against the
source, not merely successful import or a plausible prose explanation. Representative cases and
explicit limits define the initial claim; there is no claim to explain every record.

## 2. Three parts of the representation

These are semantic roles, not proposed keywords or storage formats.

| Part | What it contains | What it contributes |
|---|---|---|
| Evidence account | Source episode, actors, attributed statements, supplied facts, preferences, alternatives and their completeness, ordered events, typed observed target, missing information and conflicts | Constrains what may be claimed about the case |
| Available library | Concept meanings, legitimate operations, inference and decision rules, applicability conditions, permitted ways to combine them | Constrains what may be inferred or proposed |
| Candidate reasoning path | Selected library entries, evidence bindings, intermediate assessments, priorities or tradeoffs, state changes and a typed result or partial result | Explains one possible route through the case |

The **problem space** is the evidence and library material admitted for this case, together with
the allowed bindings and compositions. It is larger than any one path. The **search record**
describes exploration of that space: which candidates were considered, what rejected them, and
which remain possible.

```mermaid
flowchart TD
    T[Text and supplied evidence] --> E[Evidence account]
    E --> S[Problem space]
    L[Available meanings, operations and rules] --> S
    S --> Q[Search admissible combinations]
    C[Observed choice] --> Q
    Q --> P[Candidate reasoning paths]
    Q --> H[Search record]
    P --> V[Check evidence compatibility and choice match]
    V --> R[Explanation, partial result, or qualified failure]
```

The choice guides the search and checks its result. Within a fixed candidate, the result follows
from the bound evidence and selected rules. The observed answer cannot supply a missing preference
or tie-break. The search record and the candidate's reasoning steps are both useful, but answer
different questions: how an explanation was found, and how that explanation reaches its result.

The unit of work is a **bounded source episode and a named target**, not an entire dataset row by
default. A dialogue may contain several decisions by different speakers; a transcript may contain
many trials. A target can be an option, an ordinal response, an allocation, a proposition revision,
or a conditional plan. Its identity includes the actor, event or question, and time or trial.
The applicable domain supplies the comparison operation: agreement on an option label alone is
insufficient if its recipient, condition, meaning or event differs.

The proposed language must expose both a bounded search specification and a replayable candidate
path. The search may consume the observed target; replay derives its result without reading that
target as a deciding input. Their concrete syntax and search algorithm remain open. If an external
tool supplies a path and the DSL only replays it, that establishes replay support, not completed
support for the foundation's search requirement.

## 3. Evidence keeps its meaning and scope

Information about a person includes what they said, what they believe, their history, and supplied
preferences. These are distinct kinds of evidence. “Ana says the iPhone is safe” can establish an
attributed belief or stated reason; it does not establish objective product safety.

Each item needs enough context to identify whose claim it is, what it concerns, when it applies,
and where it came from. Preserve disagreement and missing information. A reported reason for the
iPhone supports that option within its stated scope. Extending it to another phone requires an
available rule connecting that reason to the other option.

The representation distinguishes:

- supplied evidence, including clearly labeled illustrative inputs;
- values or judgments derived from that evidence through an available operation;
- hypotheses about which interpretation or rule the person might have used.

Derived information is allowed. Its premises and the operation that produces it must be visible.
For example, expenses equal to 85% of take-home pay can support an arithmetic remainder of 15%.
Calling that remainder an *affordable pay cut* additionally needs a financial interpretation and
its assumptions. The arithmetic alone does not supply that meaning.

Separate information known at the decision time from information learned later. A later report
about an earlier circumstance may refine an explanation of the original decision. A genuinely
changed budget describes a changed situation. Neither silently replaces the historical evidence.

Record both when a statement was collected and the time it describes when these differ. A GSS
profile collected in 2022 or 2024 is not automatically the person's context for their reported
2020 vote. A conversation's final outcome is not an earlier premise. Private information supplied
to one negotiator is not automatically available to the other. Where timing or access is unknown,
retain that uncertainty rather than asserting that the actor knew the information.

Structured sources enter with their original question or instruction text, codebook meanings,
source codes and record locations. An adapter may decode those fields without inventing a story.
Missing alternatives remain missing: an Amazon purchase account does not establish an exhaustive
shopping set. A reported intention, an action, a crowd judgment and a later outcome stay distinct,
even when the dataset stores them in adjacent fields.

## 4. Concepts determine their permitted uses

Retain the earlier [concept design](../../CONCEPT-MODEL.md) and its
[operation-based revision](../concepts-v0.2/PROPOSAL.md): a value has an interpretation that
determines the comparisons, transformations and inferences it supports.

Purchase price, monthly payment and running cost can all be expressed in money while answering
different questions. A reference concerning one does not automatically interpret another.
Likewise, ordinal safety labels permit specified comparisons; they do not supply arithmetic
distances or justify a preference by themselves.

Dimensions describe meaningful qualities. Domains describe supported joint structures and their
operations. Properties and concepts supply distinctions and relationships used in reasoning.
Their use depends on the case: the first search design does not require every vague term to have
a numerical cutoff, a geometric region, or a probability distribution. A qualitative relation or
partially specified condition may be sufficient.

For a vague expression, distinguish the **reusable meaning** from the **case-specific binding**.
An illustrative library meaning could assess a purchase price against an applicable reference
price. Selecting the group's $14,000 statistic binds that meaning in one candidate. The resulting
assessment is “cheap under this reading,” not a newly observed personal budget or a universal
definition of cheap.

Alternative meanings must already be available. A purchase-price reading and a monthly-payment
reading may both be searched if their rules, evidence and applicability are present. The search
cannot invent the second reading after the first fails.

This applies to the first datasets as well. Object names in Psych-101 do not supply similarity
features. IPIP's numbered response categories do not, by themselves, license arithmetic or imply
that an opposite statement must receive `6 - rating`. Such operations need an explicit, sourced
library contract with applicability, uncertainty and counterexamples. An empirical or modeling
hypothesis is not a logical consequence merely because its name says “opposite” or “similar.”

## 5. What the search may propose

The observed choice can guide which candidates to inspect first. It cannot change their sources
or the conditions that make them admissible.

| Decision during search | Permitted proposal | Boundary |
|---|---|---|
| Meaning | Select an applicable interpretation from the available library | No new definition of “cheap” or “safe” |
| Reference | Bind a meaning to a supplied personal, group or population fact through an applicable relation | No arbitrary threshold or group selected without an eligibility basis |
| Personal preference | Interpret a supplied preference through an existing template | The observed choice alone does not establish a stated preference |
| General reasoning rule | Hypothesize the use of an eligible library rule | Eligibility does not establish that the person used it |
| Combination | Select and order rules through permitted composition patterns | No hidden priority, exception, tradeoff weight or tie-break |
| Consequence | Derive an assessment from the selected rules and their premises | No independent insertion of the desired intermediate or final answer |

A selected general rule can be a plausible personal process hypothesis without being a known
personal preference. For example, a supplied commute fact can make a running-cost rule eligible.
The candidate can hypothesize that Maya used that rule; it cannot say that she explicitly stated
this priority unless the evidence says so.

Every candidate must account for applicable hard requirements and stated concerns. It need not
use every eligible library rule. A rule can be eligible without being selected, and a stated
concern can be considered without determining the result. Any priority between conflicting
reasons must come from supplied preferences or a permitted library composition.

The space is bounded for each inquiry: declare the admitted information, library version,
permitted references, and composition family. Detailed size limits and search algorithms are
later work. Adding a rule, source or previously unavailable interpretation changes the space
and starts a revised inquiry; it cannot silently rescue the original result.

Each admitted operation specifies its source and version, operand meanings, prerequisites,
effect, dependencies, and behavior on missing information, conflict and ties. Composition rules
also declare priorities and stopping behavior. Numeric constants and feature weights require the
same provenance as a verbal rule. Freezing an authored threshold before inspecting answers avoids
one kind of fitting; it does not establish that the threshold is an admissible library rule.

The [batch's declarative rule rewrite](../../learning/notebooks/decision-dsl/batch-01/RULES-IN-DSL.md)
is a useful starting point: named measures, meanings and rules can compose in DSL text. However,
authoring such definitions and reconstructing a case are separate activities. A case may select
an admitted reading and bind its permitted parameters; it cannot replace a meaning with an
arbitrary new expression. The [dataset review of this design](DATASET-CONTRACT.md) also identifies
remaining needs for typed uncertainty, operation dependencies and reference eligibility.

## 6. Personal, group and population information

Use two separate decisions:

1. **Eligibility:** does this information address the relevant quality, person, situation and time?
2. **Search priority:** among eligible references, which should be examined first?

Personal, then group, then population information is a useful default search order. It is not a
universal rule that any personal number overrides any general number. An old phone price may be
less applicable to current affordability than a current spending limit. A group statistic remains
a claim about that group even when it supplies a reference in a candidate path.

The first design uses supplied, explicitly described reference groups. Membership and relevance
must be distinguishable: belonging to an income bracket establishes membership, while using that
bracket's purchase prices to interpret “cheap” requires an applicable reference rule. Discovering
new group definitions is outside this first proposal. Several supplied eligible groups may remain
alternative references.

An explicit current personal hard limit constrains every candidate to which it applies. A group
reference cannot erase it. When personal information is only a possible reference rather than a
hard requirement, alternative applicable readings may remain in the search. Preserve their
different assumptions instead of claiming that source specificity alone proves one correct.

## 7. Requirements, preferences and reasons

The three notebooks motivate three distinct roles:

| Role | Meaning | Effect on a path |
|---|---|---|
| Hard requirement | A condition the candidate must respect | A violating option cannot be rescued by a preference |
| Preference or supporting/opposing reason | A consideration favoring or disfavoring an option or property | Participates through a selected ranking or tradeoff rule |
| Interpretation with unresolved strength | It is unclear whether the statement is a requirement or preference | Keep the ambiguity, or consider separately justified readings |

“Cannot spend more than $800” and “would prefer to spend less” suggest different roles. Words such
as “can't” and “don't want to” are not universal classification rules; their interpretation also
depends on the source context. The strength assigned to a statement must be traceable to that
evidence or a permitted interpretation rule.

A soft preference is not a hard exclusion with an implicit escape clause. If price counts against
the iPhone, that opposition remains part of the path even when an existing rule gives a stated
liking priority. The path should say “considered and outweighed,” not “satisfied.” Without a rule
that resolves the conflict, the tradeoff remains unresolved.

Rule application conditions establish when a rule may participate. Its effect establishes what it
contributes. A phrase such as “growth matters” supplies a concern, while “growth outranks pay once
affordability is met” supplies a stronger ordering. The latter can be a selected library hypothesis;
it must not be mislabeled as the person's statement.

## 8. Search as reasoning

The conceptual search proceeds through the following activities. This describes dependencies,
not a required algorithm or a claim about human mental chronology.

1. Identify the decision, observed choice, options, relevant statements and unresolved meanings.
2. Gather eligible evidence and library entries within the declared problem space. Record missing
   premises and conflicts instead of filling them with a convenient value.
3. Propose a candidate: select meanings and references, interpret the statements' roles, and
   combine available reasoning rules in a permitted order.
4. Follow the candidate's implications. Record assessments, retained and excluded options,
   preferences, tradeoffs, and any remaining ambiguity.
5. Compare the resulting choice with the observation. Retain justified matches and record why
   other candidates fail, remain partial, or are inadmissible.
6. Compare the successful explanations. Preserve alternatives when the evidence does not settle
   which account is better. A first successful candidate does not establish uniqueness.

The account must identify an actual chain of dependencies: a reference licenses an interpretation,
the interpretation supports an assessment, and a decision rule uses that assessment. Naming a
concept in a path without letting it affect any reasoning is insufficient.

For sequential episodes, each candidate step consumes a scoped state and returns a result with
dependencies and any declared update. In a card-deck task, later feedback cannot determine the
earlier choice. In a dialogue, an observed clarification can revise the interpretation of an offer;
it does not create a new inference rule. Distinguish replay using the person's recorded history
from a simulation following the program's own actions. Only the former's next-step observations
are supplied by these datasets; the latter may need an environment model that is not available.

The implementation boundary follows this meaning boundary. Adapters locate and decode source
records; shared library operations may use host arithmetic. Choice comparisons, preference
resolution, reference eligibility, state updates and selection must be declared and traceable
through the DSL. A separate solver for each dataset, hidden behind a case ID, does not meet this
design even if its final answer is printed in a DSL notebook.

Search also includes learning that a supplied space is inadequate. If the observed choice cannot
be explained, identify the incompatible premises or missing prerequisites. A possible trade-in,
savings account or unstated preference is a question for further evidence, not a discovered fact.

## 9. First-step dataset requirements

The [dataset contract](DATASET-CONTRACT.md) defines the following required profiles. It incorporates
the five strongest sources from the [local review](DATASET-REVIEW.md) and all three source families
in the existing [batch 01](../../learning/notebooks/decision-dsl/batch-01/README.md).

| Source | Required capability |
|---|---|
| SCRUPLES Anecdotes | Attribute competing preferences and derive a conditional plan while separating the author's action from crowd judgment |
| CaSiNo | Represent private priorities, an offer's allocation, clarification and acceptance with actor and turn scope |
| Amazon source records | Explain a reported purchase or use decision with open alternatives and distinguish reasons from later experience |
| ChangeMyView | Represent an attributed proposition, an objection and a scoped revision without using a later edit as earlier context |
| PersuasionForGood | Keep requests, willingness, commitment and actual donation distinct; expose an unsupported intention-to-action inference |
| Psych-101 | Support conceptual judgments and sequences of choices with instruction meanings, trial state and correctly timed feedback |
| GSS | Preserve response meanings and retrospective scope; expose competing eligible group references without inventing personal reasons |
| IPIP / Big Five | Treat self-reports and ordinal response mappings as attributed, conditional hypotheses rather than exact psychological laws |

At least one admitted, nontrivial executable reconstruction must succeed in each required profile
before claiming support for all eight. Psych-101 must additionally exercise both a concept task
and a sequential task; GSS must distinguish a reported action from a judgment. Required negative
cases test ties, missing premises, conflicting references and event mismatches. A correct partial
result is useful evidence of honest limits, but cannot replace all successful reconstructions.

Batch 01 supplies concrete design evidence and a future compatibility check. Its ten programs
have their own answer-hidden predictive contract; they are not v2.4 reconstruction results. Future
programs must be able to express or explicitly challenge their assumptions and preserve their
inputs and answer meanings. The design does not require reproducing a listing-order tie-break or
turning every historical prediction miss into a match.

Other local collections test the same capabilities or require additional policies and context;
their roles remain recorded in the catalog. They are not silently declared supported because one
file imports. Unavailable sources and synthetic profiles do not enlarge the empirical success
denominator. Exact case admission and library sourcing precede any execution claim.

## 10. The three illustrations under this design

The following are conceptual walkthroughs of the supplied illustrations, not new executions or
claims that their everyday rules have been admitted from the books.

### A cheap car

Use the notebook's explicit household size of four, its illustrative daily-commute fact, and the
supplied group reference of $14,000. Daily travel is a stipulated input here: “to get to work” alone
does not establish its frequency.

| Option | Price | Seats | Running cost |
|---|---|---|---|
| SUV | $38,000 | 7 | High |
| Minivan | $12,000 | 7 | High |
| Compact | $9,000 | 5 | Low |
| Sedan | $15,000 | 5 | Medium |

One candidate selects the illustrative price-relative meaning of cheap, binds it to the eligible
group statistic, applies the household seating requirement, then uses the available lower-running-
cost preference. The first assessment excludes the SUV and sedan. The minivan and compact seat the
household. The preference distinguishes the compact.

This path depends on the eligibility of that price reference and the hypothesized running-cost
preference. The notebook's population reference supplies another possible reading. Neither
reference becomes Maya's stated budget. A newly supplied hard budget would constrain both paths.

The SUV conflicts with every price reading supplied in the notebook. The minivan instead loses
under the notebook's running-cost ranking. These are different explanations of failure. The
notebook's result for the minivan concerns its fixed rule-combination policy; it does not establish
failure under every future library composition. Merely omitting the preference leaves the minivan and compact
undistinguished, which is a partial explanation rather than a derived minivan choice.

### A safe phone

Ana explicitly likes the iPhone because she regards it as safe and prefers not to spend too much.
The illustrative iPhone costs $1,000, the Android flagship $900, and the mid-range phone $450.
The group reference is $600.

One candidate interprets the spending statement as a soft concern, uses the applicable group
reference to assess price, and selects the existing illustrative rule that gives a stated liking
priority over that concern. The price objection remains visible. A separate available preference
for the option with a stated reason distinguishes the iPhone from the mid-range phone.

The reason is attributed to Ana and scoped to the iPhone. The flagship's stipulated safety label
does not automatically give it the same stated support. A rule that transfers a property-based
reason to comparable options would create another possible path only if already available and
applicable. Conversely, explicitly brand-scoped liking need not transfer.

“My last phone cost $1,100” supplies a historical purchase price. It can become a current reference
only through an available, applicable relation. If that relation is admitted, another candidate
can avoid the price conflict and use a shorter path. The new fact alone does not establish that
this shorter explanation is better or that $1,100 is a current maximum.

### Leaving a job

Sam values growth and has an illustrative affordable-cut value of 15%. Staying has no pay cut and
low growth; X has a 10% cut and high growth; Y has a 30% cut and high growth; Z raises pay by 5%
and has medium growth.

For this walkthrough, treat 15% as a stipulated personal limit. To derive it from the notebook's
85% expense figure instead would require a supplied affordability rule and its financial assumptions.

A candidate applies the personal affordability requirement and then an available growth-first
preference among feasible offers. Y fails the requirement. X is distinguished by growth among
the remaining options. “Growth matters” is evidence of a concern; use of a growth-first ordering
is the candidate's hypothesis unless a personal priority is explicitly supplied.

Without the personal limit, a group statistic of 10% supplies a possible reference only if an
existing rule licenses its relevance to affordability. Typical accepted cuts measure behavior,
not this person's financial capacity. The population's 5% reference excludes X under that reading.
This contrast exposes dependence on interpretation, rather than proving that the most specific
available number is always the right interpretation.

## 11. Acceptable answers and their quality

First establish validity and the relationship to the observed choice. This draft proposes keeping
the following outcomes separate:

| Outcome | What may be claimed |
|---|---|
| Explained selection | An admissible path derives the declared target's meaning through supplied evidence and available rules, with matching actor, event and scope |
| Compatible but unresolved selection | The path supports several results including the target but does not distinguish it; the final selection remains unexplained |
| Rejected candidate | This particular path violates evidence, misuses a rule, or yields another result |
| Missing support | A required fact, interpretation, or operation is unavailable; the affected path cannot be completed |
| Exhausted declared space | Every permitted candidate was considered and none explains the choice within this space |
| Incomplete search | Exploration stopped before that conclusion could be established |

These describe both individual paths and the overall search: some paths may succeed while others
remain unresolved. Report both rather than allowing a single label to hide the remaining scope.

For a valid explanation, all applicable hard requirements hold, every material stated concern is
accounted for, and every inference and priority has an admissible basis. Coverage means preserving
what a concern contributes, including being outweighed; it does not mean every wish is fulfilled.
Unknown evidence is not a satisfied constraint. Contradictory evidence cannot justify arbitrary
conclusions.

Among valid explanations, compare v2.4's qualities without inventing a weighted score:

- **Specificity:** relevant personal evidence is used appropriately; a demographic detail added
  without explanatory effect does not improve the path.
- **Coverage:** material statements and contrary evidence are addressed with the correct scope.
- **Rule fit:** prerequisites and meanings agree with their use, including any hypothesized binding.
- **Economy:** unnecessary steps are absent, accounting for shared definitions and extra assumptions.
- **Correctability:** the account identifies which conclusions depend on new or revised information.

These qualities can conflict. A shorter path may rely on a weaker historical-price analogy.
Keep that comparison visible; there is no universal ordering beyond validity in this draft.
Matching the observed choice is the v2.4 gate. Predictive performance and actual-process recovery
are separate future claims, not requirements imported from v2.2's experiment proposal.

An eventual readable reconstruction should recover the path's major concepts, relationships,
reasoning steps and uncertainties from the representation and its shared definitions. Names and
free-text explanations must not be the sole location of meanings on which the path depends.

## 12. Design decisions proposed now

| Question | Proposed decision | Reason |
|---|---|---|
| What can be newly constructed? | A composition and its bindings, with licensed derived results | Preserves the user's existing-rules boundary while allowing meaningful reasoning |
| Must every eligible rule run? | No; mandatory requirements constrain all paths, and optional reasoning rules can be selected through declared compositions | Eligibility and hypothesized use are different claims |
| Are source levels an override hierarchy? | Eligibility first, specificity as a search preference; explicit applicable hard limits remain binding | A personal fact and a group reference may have different meanings |
| Can vague concerns trade off? | Soft concerns can through existing rules; hard requirements cannot | Preserves the phone/job distinction without ad hoc exceptions |
| Does retaining the choice finish the explanation? | Report it as partial unless a rule distinguishes the selected option | Avoids inventing a final selection step |
| Should a single universal theory or score govern cases? | Keep alternative declared accounts and report their differences | The local books and cases supply multiple kinds of reasoning |
| When must real datasets work? | In the first milestone, across the eight required profiles and their contrasts | Dataset evidence determines the design's initial boundary |
| Can a dataset-specific helper decide the answer? | Only through declared, versioned library semantics exposed to the DSL | Import and display cannot conceal the reasoning being evaluated |

The strongest unresolved library question is how to admit useful rules without admitting rules so
permissive that almost any choice can be rationalized. The phone's “liking outweighs the soft limit”
is a concrete example: what makes it applicable, and what counterexample would exclude it? The
first real library needs source-backed meanings and boundaries beyond a rule name or “common sense.”
The notebook library remains an illustrative input, not a theory-validated answer to that question.

The first dataset profiles and concrete starting episodes are now identified; exact case admission
and the operational rule library remain unfinished. Other open work includes resolving ambiguous
hard/soft readings and handling conflicting reference groups. Grammar, search strategy and runtime
architecture remain deferred. The source-adapter, search, replay and checking responsibilities are
specified, while the division of model-assisted work between LLM/Jev and DSL remains open. This
proposal fixes no external model-capability claim.

The next design step is to complete the source-to-operation walkthroughs and rule contracts for
the required dataset profiles, including the existing batch's conflicts and misses. Record any
missing semantic capability before choosing syntax. The [dataset contract](DATASET-CONTRACT.md)
sets the acceptance evidence; a library gap must remain visible rather than being repaired inside
a case-specific helper. The three illustrative examples remain useful teaching and contrast cases.

## Sources and relation to earlier work

The [notebook review](NOTEBOOK-REVIEW.md) maps the draft to individual cells and earlier documents.
In particular, this proposal retains operation-bearing concepts, attribution, and partial knowledge
from the concept proposals; bounded composition and target-independent candidate consequences from
the v2.2 design; and search plus choice-fit-then-quality from v2.4. It does not reinstate mandatory
held-out prediction or universal literature coverage as the present milestone.

The historical section of the root [design](../../DESIGN.md) and the retained
[evaluation document](../../EVALUATION.md) describe v2.2. Their older experimental requirements do
not govern this draft. Foundation versions, the implemented DSL, and design-draft versions remain
separate. The new dataset contract also considers batch 01 and its declarative-library rewrite as
design evidence, without changing their protocols or promoting their modeling assumptions to an
admitted rule library.
