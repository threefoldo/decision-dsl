# First-step design contract: programs on local datasets

**2026-09-26 · design draft 0.2 · Foundation v2.4.**

The user's requirement is that the DSL work on the available datasets at the first step. The
design therefore starts with real source episodes and the operations needed to explain them.
The cheap-car, safe-phone and job illustrations remain useful, but passing those alone is not
the first milestone.

This document reviews [draft 0.1, now revised to 0.2](PROPOSAL.md), the
[local dataset review](DATASET-REVIEW.md), the [batch 01 design](../validation/BATCH-01.md), its
[saved results](../../learning/notebooks/decision-dsl/batch-01/README.md), selected batch programs
and both runners, the newer [rules-in-DSL rewrite](../../learning/notebooks/decision-dsl/batch-01/RULES-IN-DSL.md),
and the [implemented v0.2 contract](../../lib/representation/decision-v0.2/GRAMMAR.md).
This is a design review, not a fresh run or verification of the batch's execution history.
It changes no dataset, notebook, program, experiment protocol or foundation snapshot.

## 1. Review findings

**The previous proposal has useful semantic boundaries, but insufficient first-step acceptance
conditions.** It permits partial knowledge, scoped reasons and bounded composition. It leaves
dataset selection and operation contracts too far downstream, however, and primarily explains
static choices between named options.

| Finding | Local evidence | Required design change |
|---|---|---|
| The result cannot always be one option name | SCRUPLES has conditional behavior; CaSiNo offers allocate resources; CMV revises a proposition; IPIP reports a rating | Define a typed target and domain-owned result comparison, with actor, condition and event scope |
| Context changes during an episode | Negotiators clarify offers; Psych-101 supplies feedback after a response | Make state, information access, event order and updates explicit |
| Missing options are normal | A purchase review often names only the bought product | Preserve open alternatives and limit the explanation to the supplied decision; do not invent rejected products |
| Search order can silently decide the answer | Batch 01 sample 07 has conflicting group majorities; its original runner selects the first group with an answer; the rewrite now reports a conflict | Separate reference eligibility, exploration order and justified decision priority |
| A frozen rule can still lack semantic warrant | Batch rules use seven equally counted features, a twice-usual-win cutoff, a one-category satisfaction shift and `6 - rating` | Require sources and operational contracts for constants, mappings and composition, as for named concepts |
| A successful import or match can conceal missing language support | The original batch runner embeds rules in Racket; the rewrite moves their bodies into DSL but retains task-shaped setup and lacks operation dependencies | Retain shared declarative rules, then complete the scoped evidence and dependency contracts |
| Two different evaluation questions coexist | Batch 01 predicts hidden answers; v2.4 constructs a path with the choice supplied | Preserve the batch's contract and label new reconstruction fit separately |

The [batch runner](../../learning/notebooks/decision-dsl/batch-01/batch-dsl.rkt) also returns the
first deck when some histories are empty and the first maximum in some tied comparisons.
These are observable modeling choices, not consequences of the words “best average.” Any future
version must expose them as admitted rules or retain the ambiguity. This finding does not require
rewriting the existing experimental artifact.

V0.2 already supports interpreted observations, open alternatives, attributed decision content,
several conceptual operations, explicit policies and operation traces. The new design should reuse
those meanings. Integrated search, candidate comparison and dataset-spanning stateful composition
remain requirements; they are not established by either existing runner.

### The newer declarative library is useful design evidence

The batch directory gained a [declarative library](../../learning/notebooks/decision-dsl/batch-01/library/everyday-v1.dsl)
and [general interpreter](../../learning/notebooks/decision-dsl/batch-01/rule-dsl.rkt) during this
review. Their source was inspected, not changed or executed. The accompanying note reports parity
on 100 rule answers; that is a reported comparison, not a result independently reproduced here.

The rewrite makes measures, contextual meanings, rules and their compositions visible, reuses one
group-choice rule, and makes several former tie-breaks explicit. Sample 07's revised policy reports
conflicting groups instead of selecting by listing order. These are concrete improvements to retain.
They expose four remaining design requirements:

- **Binding versus redefining.** The new `reads (WORD args) as EXPRESSION` accepts a new expression
  as a meaning. During reconstruction, a program must instead select an admitted reading and bind
  permitted parameters. Authoring a new expression belongs to a separately reviewed library version.
- **Typed uncertainty.** Several lookups return `#f` for missing information, and conditionals use
  ordinary Boolean branching. Missing, false, inapplicable and tied results need distinct semantics;
  absent evidence cannot silently justify an `else` branch or a feature agreement.
- **Trace rather than just rule text.** The new verdict function currently emits `uses: []` and a
  rule's `says` string. Shared rule bodies are inspectable, but a run still needs the actual operand
  values, operation results and dependencies to meet this design's debugging requirement.
- **Meaningful specificity.** The revised group policy ranks by the number of `by` attributes.
  Attribute count alone does not establish relevance or comparability. Eligibility and any priority
  between references need their own admitted relation, even when equal-count conflicts are retained.

Generic field access can replace task-specific lookup names, as the rewrite suggests, provided
the values retain their interpreted quality, provenance, actor and temporal scope. Merely replacing
many accessors with one untyped accessor would lose the earlier concept design's essential boundary.

## 2. The unit of work and shared program boundary

A case is a **source episode, actor and target**, accompanied by admissible information and a
frozen library. A source row is merely a storage unit. One dialogue can supply multiple episodes;
one Psych-101 transcript contains many response opportunities.

| Input or artifact | Minimum meaning |
|---|---|
| Source packet | Dataset/version, record ID and exact field, span, turn or trial; original instruction/question text and any response codebook |
| Evidence | Attributed facts, beliefs, reasons and preferences; source time and described time; known, missing, conflicting or uncertain status |
| Information scope | What was supplied to each actor and when; distinguish a reconstruction reference from something the actor demonstrably knew |
| Alternatives | Supplied options and properties; closed, open or unknown extent; an offer or conditional plan may be structured |
| Target | Actor, question/event, time, output kind and observed value; separate the target from premises that can justify it |
| Library | Versions, admitted meanings and rules, allowed parameters, applicability and composition limits |
| Program result | Derived value or partial result, assumptions, dependencies and operation trace; search status recorded separately |
| Check | Source compatibility, admissibility, result comparison and limits of the claim |

Structured records enter with the text that defines them: instructions, item wording, labels and
codebooks. Decoding a response code is permitted; fabricating a natural-language motive is not.
If necessary wording is absent, that is a source gap.

The semantic responsibilities are:

```text
Source records + wording/codebooks -> evidence account
Evidence + observed target + frozen library + bounds -> search specification -> candidate paths
Evidence + fixed candidate path -> forward execution -> typed result + dependencies
Result + observed target + source evidence -> verification record
```

Both the search specification and candidate path must be inspectable language-level artifacts.
The search can know the target, as v2.4 requires. The fixed candidate cannot use it as a resolving
premise or tie-break. Relocating a target-derived label into an input field does not remove this
restriction. Dependency checks must follow the data's origin.

Adapters may locate records, decode fields and recover declared ordering. Shared host routines
may implement arithmetic and library operations. Any derived statistic used for reasoning must
retain its population, filters, version, calculation and applicability; an adapter cannot silently
choose the reference group, semantic features, winner or priority. Domain-specific libraries are
allowed. An independent hidden decision procedure for every dataset does not satisfy a shared DSL.

For temporal cases, distinguish two executions:

- **Replay against observed history:** infer the next response using only the permitted prefix;
  then consume the recorded subsequent event for the next episode.
- **Simulation of the candidate's actions:** advance using what would follow from the candidate's
  own actions. This requires an applicable environment model. Recorded feedback for the human's
  different action cannot be reused as if it followed from the simulated action.

Replay is sufficient for the initial sequential cases. Full dialogue generation, autonomous
negotiation and unobserved counterfactual environments are not first-step requirements.

## 3. Required dataset profiles

The initial design must cover the five recommended narrative/dialogue sources and the three
source families already exercised in batch 01. The following are concrete starting episodes,
not newly admitted cases or approved library entries. Exact provenance is in the
[dataset review](DATASET-REVIEW.md) and [catalog](DATASET-CATALOG.md).

| Profile and starting evidence | What a program must represent and execute | A check that can expose a wrong design |
|---|---|---|
| **SCRUPLES:** conditioner compromise, record `cyOvGThagb9I724Hh32DdzLNcnqgumLo`, archive train line 9 | Bind the two people's reported preferences to an existing conditional-choice composition; return the reported plan under its qualified home/away conditions | Changing whose preference is represented or flattening the plan to one unconditional product must be detected; the crowd's moral label is not the author's choice |
| **CaSiNo:** conversation `utterance_0`, clarification and final offer before `Submit-Deal` / `Accept-Deal` | Maintain speaker-specific priorities and the interpreted current allocation; derive a plausible acceptance through an admitted rule | Exchanging the giver and recipient changes the offer's meaning; later satisfaction cannot justify acceptance |
| **Amazon:** `amazon-phone-stand-1/source.review.json` | Connect the stated hands-free/keyboard need to a reported purchase or use decision through licensed relations; preserve unknown alternatives | Post-purchase weight and case-fit experience must not become established pre-purchase knowledge; purchase reproduction cannot claim optimization over all products |
| **ChangeMyView:** thread `t3_2ro9ux`, revision at `t1_cnhrvq7` | Represent the attributed meaning of “natural,” the objection, and the scope of the reported revision; apply an available conceptual reasoning rule | A delta flag alone is not a proposition or a reason; a later edit to the opening post cannot become an earlier premise |
| **PersuasionForGood:** conversation `0`, willingness at utterance `19` | Represent and reason about the expressed commitment as a target distinct from the actual donation | The stated $0.20 and recorded $0 donation cannot be merged; explaining the commitment does not explain the zero payment |
| **Psych-101:** batch odd-one-out cases and card-deck cases, supplemented by category tasks where needed | Use operation-bearing concepts for similarity/category judgments and a scoped history for sequential rules | Preserve ties; object names alone cannot supply feature values; current feedback cannot decide the current response |
| **GSS:** batch 06–08, reported vote and financial satisfaction | Decode nominal/ordinal answers and compare candidate interpretations using eligible references; preserve the distinction between reported action and judgment | Two incomparable group references must not become one winner through storage order; later survey demographics need temporal justification for a 2020 vote account |
| **IPIP / Big Five:** batch 09–10 | Apply admitted relations between attributed self-descriptions and their ordinal response meanings | “Opposite” does not automatically establish equal-and-opposite ratings; ambiguity or disagreement cannot become proof of an irrational respondent |

Each profile needs at least one **nontrivial, admissible executable reconstruction** matching its
declared target before it can be claimed supported. Psych-101 needs both a concept case and a
sequence case; GSS needs both an action report and a judgment. The PersuasionForGood starting
case can target the expressed commitment; its unexplained actual payment remains a separate
negative check. A direct copy of the observed answer into the result is not a reconstruction.

These requirements do not guarantee that each proposed starting episode already has enough
admitted rules. If a rule is missing, retain the episode and record the gap. Review a shared
library extension separately or select another source episode with documented eligibility;
do not invent a successful rule inside the case. Keep all attempted and excluded cases visible
so that the milestone cannot be satisfied by silently discarding difficult examples.

The existing ten batch programs remain required **design comparisons**. The eventual language
must express their relevant concepts, inputs and control choices or report a precise unsupported
operation. It need not preserve unwarranted assumptions as default semantics. Their published
misses remain misses under their original predictive contract, regardless of any new reconstruction.

## 4. What the remaining local datasets contribute

The inventory has 69 review units, including subsets, copies and unavailable releases. It is not
69 independent datasets, nor 69 mandatory positive reconstructions. Every family has a role;
the initial executable claims are bounded by the profiles above.

| Local sources | Relation to the first design |
|---|---|
| Many Labs 1/2, Choices13k, correction data, OpenNeuro behavior | Exercise question/condition meanings, feedback, actor scope and response coding; distinguish individual responses from aggregate rates and retain missing stimulus text |
| RealPersonaChat, SHP, Stack Exchange, HappyDB, Druglib | Use the narrative/dialogue profile after selecting episodes with actual targets; distinguish author actions from reply popularity, advice and later experience |
| MIND, KuaiRand, Complete Journey, Instacart | Exercise exposure, history and set-valued actions where context exists; clicks or baskets provide weaker reasoning constraints than reported reasons |
| EdNet and Lichess | Exercise temporal actions and state transitions; source metadata or legal moves do not supply private reasoning |
| Wikipedia deletion, Chromium, SCOTUS, Voteview/GovInfo | Reuse attributed claims, roles and chronology; collective authority, policy and missing context need additional library contracts before a positive support claim |
| HMDA and MIMIC demos | Exercise distinct actors and action/outcome events; domain policies and full reasoning remain missing |
| SBIC and SCRUPLES Dilemmas | Exercise attributed judgments and disagreement, not an author's performed action |
| LIGHT, Gutenberg, book cases and authored controls | Exercise explicit meanings, reported fictional motives and stipulated consequences, with their provenance retained |
| Synthetic/derived personas, fitted answers and duplicated source stores | Support controlled examples or source discovery; they do not add independent human verification evidence |
| Metadata-only or inaccessible releases | Remain unavailable, not failed DSL cases |

This is a mapping of requirements, not evidence that these additional sources already execute.
Before expanding support to a family, select an episode and identify any capability not exercised
by the required profiles. Large-scale ingestion and corpus-wide performance are later milestones.

## 5. Library contracts needed before syntax is finalized

Every rule needs an identifiable source, semantic scope and operation. A name such as
`side-with-the-group` is insufficient. The first library must specify:

- **Concept operations:** permitted equality, ordering, similarity, category and response mappings;
  required features, units and uncertainty behavior.
- **Evidence operations:** attribution, temporal/access scope, applicable reference binding and
  explicit derivation, without promoting a belief or statistic into a personal fact.
- **Reasoning composition:** conditions, exclusions, support and opposition, justified preference
  resolution and selection; preserve ties unless an eligible tie rule exists.
- **State and event operations:** update an interpreted offer, consume observed feedback, or revise
  an attributed proposition without rewriting previous states or inventing rules.
- **Search operations:** enumerate the admitted meanings, bindings and compositions within declared
  finite limits; retain candidates, rejections and unresolved branches.

Library authoring and case reconstruction are separate activities. A language may support writing
new rules, but a reconstruction program selects from the pinned definitions and parameter domains.
Per-case expression overrides are not an escape from the no-invented-rules requirement.

For each entry, record operand/result meanings, prerequisites, effects, provenance, parameter
sources, and missing/conflicting/tied behavior. Source-backed scope includes counterexamples that
make the rule inapplicable. Hypothesizing the use of an admitted rule is allowed; claiming the
person stated or consciously consulted it requires separate evidence.

For example, seven equally weighted features do not follow from the instruction “least similar.”
The batch's concepts and similarity procedure are authored modeling inputs until admitted with
their limitations. Similarly, a symmetric reversal of an ordinal scale can be a declared mapping,
but it is not automatically a law of self-description. A later cohort's vote share is not evidence
that a person consulted that cohort before voting.

## 6. What “works” means

For a successful reconstruction, all of the following are required:

1. **Faithful source account.** Retain the actor, question/event, supplied reasons, relevant contrary
   evidence, uncertainty, scope and alternatives' completeness. No added motive or erased conflict.
2. **Admissible construction.** Concepts, rules, constants and priorities come from the declared
   library or supplied preferences. Bindings meet applicability conditions. No target-as-premise.
3. **Executable semantics.** The declared candidate runs through the DSL's shared contracts and
   returns its dependencies and intermediate judgments. Meaning needed to reach the answer cannot
   live only in a comment, notebook explanation or opaque dataset solver.
4. **Typed target match.** The result derives the target's meaning under the declared comparison,
   including its actor, time, condition and event. A set containing the answer is partial, not exact.
5. **A readable account.** From the program and library, a reader can recover the major concepts,
   relations, rules, assumptions and missing information. LLM back-translation is a diagnostic;
   fluent prose cannot substitute for execution or source fidelity.

Search additionally reports its declared space, bounds, attempts and termination status. A valid
path found, an exhausted finite space, missing support and a stopped search have different meanings.
A saved candidate trace alone is not evidence that exhaustive search occurred.

The first collection must include the following challenges, with expected consequences fixed
before execution. These are program checks, not claims about unseen human behavior.

| Challenge | Required behavior |
|---|---|
| Change only the observed target after fixing a candidate | Candidate replay stays the same; match status may change. A new search can choose a different candidate |
| Remove an essential preference, feature or source premise | Dependent conclusions become unresolved or use another already admitted path; missing is not false and no convenient default is invented |
| Equalize previously distinguishing alternatives | Report the tie unless a declared applicable rule resolves it |
| Reorder equivalent, unordered references or rename opaque IDs | No change in substantive result; explicit semantic priority remains distinct from storage order |
| Change later feedback, final satisfaction or donation metadata | An earlier result is unaffected unless the purported premise was actually a later report about an earlier fact and is explicitly scoped that way |
| Supply conflicting eligible references | Preserve separate hypotheses or use an admitted conflict rule; do not claim uniqueness from exploration order |
| Ask for an intention and then an actual action | Return/check different event meanings, as the donation example requires |
| Stop search before all candidates have been checked | Report incomplete search, not impossibility |

Report outcomes by case and profile: explained target, compatible set, mismatch, missing evidence,
missing library operation, language gap, rejected construction and incomplete/exhausted search.
Keep attempted cases in the denominator and source duplicates identifiable. A correct negative
result demonstrates an important boundary, but a collection consisting only of unresolved results
does not demonstrate useful reconstruction. No arbitrary accuracy percentage is adopted here.

## 7. Completion and preservation

The next **design** deliverable is a source-to-operation account for each required profile, the
minimal sourced library contracts, and unresolved semantic decisions. Only then should syntax and
runtime work begin. The first **executable** milestone is complete when the positive profile
requirements, negative checks, shared-language boundary and reproducible traces above are met.
Neither is claimed complete by this document.

The active default remains v2.4: the observed selection is available during reconstruction.
Batch 01 remains an answer-hidden predictive experiment under its own protocol. Reusing its now
visible answers for a future reconstruction is permitted when labeled as reuse, but cannot become
new unseen-answer evidence. R01's original split and the persona experiments' reserved rows are
not reopened by this design review.

The narrower [validation dataset note](../validation/DATASETS.md) predates this broader review.
Its claim that advice posts are the only source of first-person reasons does not govern this
design: local negotiation and persuasion dialogues, CMV, SCRUPLES and reviews already supply such
evidence with different chronology limits. The root README and historical evaluation guidance
still contain v2.2 predictive language; [the current design entry](../../DESIGN.md) points to this
contract and the v2.4 proposal. These older protocols are preserved, not silently reclassified.

Only the current design entry and proposal are revised alongside this new contract. No change
to adopted foundation semantics, source records, existing libraries, notebooks or reported scores
is asserted. Remaining rule gaps and source ambiguities must be resolved visibly before a dataset
support claim can be made.
