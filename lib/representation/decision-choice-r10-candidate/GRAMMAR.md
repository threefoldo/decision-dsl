# Choice r10 candidate — compositional partial descriptions

2026-09-06. Breaking, provisional successor to the personal-description direction in r9.
This is not an in-place upgrade, a replacement for the prospective V6 resolver language,
or a claim of V1 completeness. Vocabulary is intentionally broader than a minimal kernel;
every operator below has fixed semantics. No cases or frozen historical grammars are migrated.

## Vocabulary first

| Family | Forms | Preserved distinction |
|---|---|---|
| Core and binding | decision, subject, entity, dimension, define, ref, alternatives, option, context | A choice question, neutral content and reported content are distinct |
| Choice and value | considered, selected, compare, prefer, requires, consequence, support, oppose, reference, measurement | Membership, consideration, conditions, reasons, judgments and adoption do not collapse |
| Quantities | quantity, difference, <, <=, =, >, >= | Explicit units and reference operands; no inferred weights |
| Scope and information | and, or, not, under, at, available, believes, expects, hypothetical, prediction-question | Negation, conditionality, belief ownership, event time and information availability |
| Communication and desire | asserts, asks, requests, commands, desires | Content versus communicative force versus desired outcome |
| Actions and participation | accept, reject, sibling-of, visit, travel, smoke, habitual, discussion, witness, choose | Defined relations with participants, not sentence-shaped IDs |
| Plans and occurrences | means, plan, intends, implementation, occurs, temporal, time | Open means, committed responses, occurrence reports and temporal constraints |
| Qualification library | permission, autonomy, validity, emotion | Permission, assessment and emotion attribution—not generic influence |
| Uncertainty library | possibilities, range, uncertain, mass, distribution, weight | Support, exact probability and valuation impact |

These are versioned core/library forms together, not a small keyword count achieved by
hiding another vocabulary in data. Primitive/domain boundaries remain provisional. The
action library is deliberately finite; it is not an arbitrary verb slot.

## Small complete program

Patient N's inspected interview excerpt expresses a wish to witness discussions about her,
not a treatment selection. The source pointer and bounded account are in E03 of the
[literature collection](../../../learning/notebooks/decision-dsl/meaning-collection-v1/collection/extracted-accounts.json).

```racket
(decision treatment
  (subject "treatment choice")
  (entity patient person "Patient N")
  (define discussion-content (discussion ? (ref patient)))
  (alternatives open)
  (context (desires (ref patient)
             (witness (ref patient) (ref discussion-content)))))
```

`discussion` encodes who is discussed, `witness` encodes the person's participation,
and `desires` preserves the wish. The unknown discussing group is not inferred. This is
not a known treatment alternative, selected treatment or observed attendance. The open
empty option list means no options are supplied, not that none exist.

Ordinary typed nested records are a sufficient alternative for this example. The candidate
adds one frozen authoring grammar, binding discipline and shared queries; cross-domain
compression and superiority over typed data remain unproven.

## Exact core grammar

```text
Program = (decision ID Clause ...)
Clause  = (subject Phrase)                         exactly once
        | (entity ID EntityKind Phrase)
        | (dimension ID Unit Phrase)
        | (define ID Expr)
        | (alternatives open|closed Option ...)    exactly once
        | (context Expr)
Option  = (option ID Expr)
Expr    = ? | #t | #f | (ref ID) | LibraryApplication
EntityKind = person | group | object | place | institution | model
```

The root ID denotes this question, not a Program/Resolution or occurrence. Its subject is
a short topic label, not an encoded question operator. Related decisions and automatic
identity across descriptions are not implemented in this candidate. All names share
one local namespace; duplicates, unresolved refs, cyclic definitions and recursive
options fail. Forward references are allowed.

`define` names neutral, typed content. It never asserts it. `context` records only
its outer proposition as source-described content, not independently verified world truth.
The same defined term can appear within beliefs, desires or hypotheses without gaining
a standalone assertion. Multiple conflicting contexts coexist; no majority vote,
last-record overwrite or default logical closure is applied. Order of clauses is not
time, priority or a human reasoning trace.

Options have action/content/plan bodies, not merely suggestive names. Mechanical acceptance
of an arbitrary content body does not establish that it is an actual alternative: source
review must reject an option containing only an eligibility condition while its ID
secretly means “accept”. Open lists can be empty; closed lists require at least two
grounded options. No other/do-nothing option is synthesized.

Entity/dimension phrases are nonempty, at most eight words/100 characters, without sentence
punctuation or line breaks. IDs/units start with a letter and contain letters, digits or
hyphens. Leaves name entities, dimensions, nominal units or source-relative time anchors;
they cannot define missing operations. A short phrase is not automatically semantically
acceptable. Price is a dimension, not an operation.

`?` is a position-typed unknown, never a dummy entity or selected option. Missing content
does not entail falsehood. Unknown references are errors, not unknown values. An unknown
comparison differs from asserted incomparability. Omission of a selection is unknown
source selection, not evidence of undecided deliberation.

## Library contracts

Notation: person/group/object/place/institution/model are entity references or `?`;
decision refers to the root question; option and dimension require matching bindings.
Content includes truth literals and permission content. Action, plan, means, time, support,
mass, distribution and weight are distinct result kinds. Result kinds are not extensible
by instance declarations. A ref has its binding's type, including a quantity's nominal unit.

Bare numbers/strings are accepted only in specified data slots. number? means finite number
or `?`; number means finite known number. truth is #t/#f/?. probability is an exact finite
number in [0,1]. Enums, unit IDs, phrases and relation sets cannot be replaced by `?`;
put an unknown in the semantic content slot instead of inventing an enum.

All fixed arguments are required; variadic arguments have the stated minimum. Parentheses
fully determine nesting—no implicit precedence, attribution propagation, condition firing,
adoption, effect execution or entailment occurs.

| Application operands (excluding keyword) | Result | Meaning |
|---|---|---|
| `time phrase` | time | Source-relative temporal anchor; the phrase supplies no inferred order. |
| `quantity number? unit` | quantity | Measured or reference amount in an explicit nominal unit; ? is unknown amount. |
| `difference quantity quantity` | quantity | First amount minus reference amount in identical units; never inferred valuation. |
| `< quantity quantity` | content | Strict numeric comparison; unknown operands preserve ?. |
| `<= quantity quantity` | content | Inclusive numeric comparison in identical units. |
| `= quantity quantity` | content | Numeric equality in identical units; not identity of people, decisions or meanings. |
| `> quantity quantity` | content | Strict numeric comparison in identical units. |
| `>= quantity quantity` | content | Inclusive numeric comparison in identical units. |
| `and content{2+}` | content | Conjunction within one content scope, not merging independent reports. |
| `or content{2+}` | content | Alternative propositions, not a lottery or selected option. |
| `not content` | content | Negates the contained proposition; does not negate a reason or retract belief. |
| `under content content` | content | Conditional assertion: second content is qualified by first; no trigger execution. |
| `at time content` | content | Temporal scope of described content, not availability of information. |
| `available person time content known\|unavailable\|unknown` | content | Availability to this person at this information boundary, independent of described event time. |
| `sibling-of person person` | content | First is a sibling of second; does not derive obligations, sex or consent. |
| `accept person object` | action | Agent accepts a specified offer/proposal; description is not adoption or execution. |
| `reject person object` | action | Agent declines a specified offer/proposal; not absence of evidence or mere non-selection. |
| `visit person person place` | action | Agent visits the second person at a place; action description, not occurrence. |
| `travel person place place` | action | Agent moves from origin to destination; no transport mode or actual movement inferred. |
| `smoke person` | action | Agent smokes; no occurrence or habit mechanism inferred. |
| `habitual action` | content | Action is described as customary or recurrent, not diagnosed as a learned habit. |
| `discussion group person` | action | Group discusses the specified person; topic details and authority remain unknown. |
| `witness person action` | action | Person observes the specified activity; not choosing, consenting or controlling it. |
| `choose person decision` | action | Person resolves the referenced choice question; selected alternative not supplied by this description. |
| `asserts person content` | content | Person asserts contained proposition; does not establish its truth. |
| `asks person person content` | content | Speaker asks addressee whether the content holds; no answer is asserted. |
| `requests person person action` | content | Speaker requests addressee's described action; no pressure, authority or compliance inferred. |
| `commands person person action` | content | Speaker directs addressee to perform action; no legitimate authority or compliance inferred. |
| `believes person accepts\|rejects\|uncertain content` | content | Attributed stance about nested content; inner content is not asserted outside this scope. |
| `expects person content` | content | Holder's expectation, not a probability, fact or normative demand. |
| `desires person content/action/plan` | content | Holder wants the described condition or activity; not adoption or attainment. |
| `intends person action/plan time` | content | Future-directed intention with time target; no selection or execution implied. |
| `hypothetical content` | content | Enclosed content is stipulated for a hypothetical situation, not observed. |
| `prediction-question person person decision` | content | First person is asked to predict second person's resolution of the question; no answer or own intention inferred. |
| `considered person option time` | content | Reported consideration of this option at a stage; not availability, rejection or adoption. |
| `selected person option time` | content | Reported adoption of this option; no resolver or completed action is required or inferred. |
| `compare person option/object option/object dimension better\|worse\|equal\|incomparable\|unknown` | content | Value-scoped qualitative judgment; unknown order differs from asserted incomparability; no cardinal scale required. |
| `prefer person option option` | content | Reported strict preference for first over second; not a global ranking or selected result. |
| `support content content/option` | content | First content is given as a reason for target; not sufficient rule, proof or verified cause. |
| `oppose content content/option` | content | First content is a reason against target; not logical negation or automatic defeat. |
| `requires option content` | content | Source-stated necessary condition on option; separate from what is believed, preferred or selected. |
| `consequence option possible\|expected\|intended\|stipulated content` | content | Modal consequence of the particular option; no actual result or default probability. |
| `reference person dimension quantity time` | content | Holder's reference amount for this dimension/time; not an outcome or automatically prior wealth. |
| `measurement object dimension quantity` | content | Reported magnitude for a subject/dimension; cannot stand for a multi-participant Boolean relation. |
| `means action/plan action/plan` | means | First goal/activity is to be achieved by second method; ? method explicitly leaves how unresolved. |
| `plan action/plan means{0+}` | plan | Intended end plus described means links; plan content is neutral until attributed as intended. |
| `implementation person action/plan content action` | content | Committed cue-response plan serving an end; not a forecast, mere implication or observed execution. |
| `occurs action time occurred\|ongoing\|not-occurred\|unknown` | content | Occurrence report separate from action content and intention; identities are local descriptions, not automatic event coreference. |
| `temporal time RelationSet time` | content | Set of possible oriented interval relations; no calendar dates, probability or causal relation inferred. |
| `permission person person action granted\|refused\|withdrawn\|unknown` | permission | Scoped reported permission from authorizer to actor for action; not autonomous or institutionally valid consent by default. |
| `autonomy permission truth truth truth` | content | Reported qualification assessments: intentional authorization, substantial understanding, substantial absence of controlling influence. Not a clinical/legal certification algorithm. |
| `validity permission institution phrase truth` | content | Reported validity under the named institution and rule version; rules are cited, not implemented or certified. |
| `emotion person fear\|anger\|sadness\|joy\|guilt\|love content/action/decision decision felt\|anticipated` | content | Attributed emotion kind, eliciting target, decision target and mode; no automatic reason or causal policy. |
| `possibilities open\|closed quantity/object/truth{0+}` | support | Unweighted possible values for a variable; closed is exhaustive, open may omit possibilities. |
| `range unit number number` | support | Inclusive numeric support bounds, not a distribution or estimated tolerance. |
| `uncertain person object dimension support` | content | Holder-scoped support for a subject's dimension; not a distribution over states. |
| `mass quantity/object/truth probability` | mass | Exact nonnegative probability of one support value; value and chance are different operands. |
| `distribution support mass{1+}` | distribution | Explicit complete finite distribution over closed enumerated support; no automatic normalization or inferred prior. |
| `weight model content number?` | weight | Model-specific valuation parameter for content, explicitly not a probability or degree of belief. |

### Additional checks and identity

Numeric comparisons/difference require identical known units. USD and EUR, or hour and
minute, are not interchangeable. Unknown amount produces unknown calculation; dimension
bindings in measurement/reference must match quantity units. Qualitative compare relates
two distinct option/object references under a holder and dimension; it does not need
absolute values. It establishes neither a total order nor a utility scale.

Requests, commands and permission check a known recipient against the explicit agent of
visit/travel/smoke/witness/choose/accept/reject. There is no implicit actor inheritance.
Unknown participants remain unknown. Group discussion is not a complete speech/authority
ontology. Habitual means customary/recurrent, not a learned habit diagnosis.

A plan is neutral content; intention is separately owned and time-targeted. Means links
describe a goal and its method; unknown methods remain `?`. The plan's listed links need
not exhaust every real step. No scheduling, fallback, loop, revision or goal-attainment
inference is implemented. Implementation is an explicitly reported committed cue-response
plan, not any conditional statement. A contextual commitment is not physical execution.

Temporal relations are the closed set before/meets/overlaps/starts/during/finishes/equal
and after/met-by/overlapped-by/started-by/contains/finished-by. They describe nonzero interval
relationships in the ordinary Allen orientation; before is strictly ending before the
other starts, meets shares an endpoint, during is strict containment, and equal matches
both endpoints. Overlaps starts earlier and ends inside the other; starts/finishes share
the respective endpoint with shorter duration. The remaining names are inverses. A
temporal clause must supply a nonempty duplicate-free relation set. No calendar parsing,
global consistency solver, causal inference or event identity merge is performed.

Possibilities are homogeneous in type and quantity unit, without duplicate or unknown
states; open may be empty, closed may not. States must resolve to known literal quantities,
objects or truths, not arbitrary computed expressions or unknown amounts. Quantity state
identity compares numerical value and unit, so 1 and 1.0 in the same unit are not distinct
states. Probability queries may calculate a supplied quantity expression before lookup.
Range has ordered inclusive bounds.
Distribution is intentionally restricted to **known complete finite probabilities**:
closed enumerated support, each state exactly once, exact sum one. Partial probabilities,
joint/conditional distributions and densities remain unimplemented; keep unweighted
support or the source gap instead of normalizing. A weight is not a probability even if
its numeric value happens to match one. Model identity names the parameter's model;
it does not supply a hidden model implementation.

Permission, autonomy and validity are separately qualified reports. The three autonomy
operands state intentional authorization, substantial understanding and substantial absence of controlling influence.
They do not mechanically certify autonomy, and a signature cannot populate them.
Validity cites an institution and rule version but does not implement the rules or decide
current law. Emotion values classify explicitly attributed content only; no stable trait,
causal mechanism, motive sufficiency or numeric affect is inferred.

## Executable operations

Require `core.rkt` from Racket; programs are data read by its closed parser, never eval'd.
Every program-taking operation validates the whole program. No source text, case-ID lookup, LLM, host
function declaration, network, filesystem action or code escape appears inside a program.

| Racket function | Meaning and result |
|---|---|
| parse-decision P | Immutable typed model or explicit error; no human reasoning execution |
| read-decision Port | Exactly one program, with custom readers/languages/reader graphs disabled |
| term-of P ID | Fully expanded neutral content, preserving operator nesting; does not assert it |
| contexts-of P | Expanded outer reported contents; refs resolve but embedded scopes remain intact |
| occurrences-of P Keyword | Only contexts whose **outermost** operator matches; empty means no represented top-level match |
| evaluate-expression P Expr | quantity/difference/numeric predicates/Boolean composition only; unsupported epistemic or action truth stays ? |
| probability-of P DistributionID Value | Mass of represented state; ? for unknown value/amount; not-in-support for a known unmatched state; wrong kinds/units, weights and bare supports fail |
| response-for P ImplementationID #t/#f/? | Caller-supplied cue status gives prescribed response/inactive/pending, only for a top-level reported implementation; no action or adoption |
| interval-intersection Set ... | Common allowed relations in stable library order, or conflict; does not infer causation or resolve contradictory sources |

`occurrences-of` names occurrences of an operator **in the representation**, not events
in the world. A caller seeking event reports queries 'occurs. At/under/hypothetical/believes
are not automatically stripped by this query. A time-scoped selection therefore remains
inside that context; a query must explicitly inspect the qualified tree.

No run-decision ranking API is inherited. Describing a requirement is not executing
a selection policy; evaluate-expression can inspect its supplied numeric predicate.
This candidate's executable promise is typed meaning construction and bounded queries,
not a resolver or simulation.

## Keyword and value review checklist

These are author-side grammar checks, never a visible checklist in learning notebooks.

- Every operation is in signatures.rkt with exact kinds/arity, scope and nonclaims above.
- Every sourced relation has explicit operands; neither an ID nor a Boolean property supplies its meaning.
- Definitions are neutral; nested beliefs, wishes and hypotheticals cannot leak into outer claims.
- Choice membership, consideration, preference, adoption and occurrence remain separate.
- Numbers carry units and roles; possibility support never defaults to a probability.
- Unknown, false, not-in-support, pending and malformed input remain distinct.
- Renaming identifiers preserves operations and roles; substituting participants/operators changes relevant query results.
- Source review rejects invented alternatives, stronger participation/authority, missing qualifiers and semantic work hidden in data.
- Case reviews, isolated back-translations and compression measurements must be renewed for r10, not inherited from r9 or literature lessons.

See [REVIEW.md](REVIEW.md) for both evidence tracks, old/new differences, all card dispositions
and the compatibility boundary. This syntax is frozen only as a reviewable candidate.
