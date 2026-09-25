# Fixed decision content library · v0.2

All operators below are typed constructors with fixed meanings. Most describe content; only the mathematical/Boolean fragment computes truth. A definition does not assert its content. The whole model and resolution rules are defined in [GRAMMAR.md](GRAMMAR.md).

The internal operand name `quantity` means an **interpreted dimension value**, including nominal and ordinal values. Its quality and role refine this type; it never means a bare number with a unit. `dimension` means an operation-bearing quality. `content` also admits truth and permission. `(kind ...)` is a union, `(many Type Minimum)` a variadic suffix, and `(enum ...)` a closed literal vocabulary. Unknown `?` is position-typed. `number?` is a finite model parameter or unknown, not an unqualified observation.

Local identifiers begin with a letter and contain letters, digits or hyphens. Short noun phrases are nonempty, at most eight words/100 characters, with no sentence punctuation or line breaks. Long source attributions and source category labels use their own string positions, not content-expression loopholes.

| Operator | Operands | Result | Meaning |
|---|---|---|---|
| `<` | `(quantity quantity)` | `content` | Licensed same-quality comparison returns less; no order is assumed from numeric storage. |
| `<=` | `(quantity quantity)` | `content` | Licensed comparison returns less or equal. |
| `=` | `(quantity quantity)` | `content` | Licensed equality or comparison; quality and role must match. |
| `>` | `(quantity quantity)` | `content` | Licensed comparison returns greater. |
| `>=` | `(quantity quantity)` | `content` | Licensed comparison returns greater or equal. |
| `accept` | `(person object)` | `action` | Agent accepts a specified offer/proposal object; description alone does not assert adoption or execution. |
| `and` | `((many content 2))` | `content` | Conjunction within one content scope, not merging independent reports. |
| `answer` | `(quantity)` | `content` | An offered interpreted response value; neither an adopted answer nor a computed resolution. |
| `asks` | `(person person content)` | `content` | Speaker asks addressee whether the content holds; no answer is asserted. |
| `asserts` | `(person content)` | `content` | Person asserts contained proposition; does not establish its truth. |
| `at` | `(time content)` | `content` | Temporal scope of described content, not availability of information. |
| `autonomy` | `(permission truth truth truth)` | `content` | Reported qualification assessments: intentional authorization, substantial understanding, substantial absence of controlling influence. Not a clinical/legal certification algorithm. |
| `available` | `(person time content (enum known unavailable unknown))` | `content` | Availability to this person at this information boundary, independent of described event time. |
| `believes` | `(person (enum accepts rejects uncertain) content)` | `content` | Attributed stance about nested content; inner content is not asserted outside this scope. |
| `choose` | `(person decision)` | `action` | Person resolves the referenced choice question; selected alternative not supplied by this description. |
| `commands` | `(person person action)` | `content` | Speaker directs addressee to perform action; no legitimate authority or compliance inferred. |
| `compare` | `(person (kind option object) (kind option object) dimension (enum better worse equal incomparable unknown))` | `content` | Value-scoped qualitative judgment; unknown order differs from asserted incomparability; no cardinal scale required. |
| `consequence` | `(option (enum possible expected intended stipulated) content)` | `content` | Modal consequence of the particular option; no actual result or default probability. |
| `considered` | `(person option time)` | `content` | Reported consideration of this option at a stage; not availability, rejection or adoption. |
| `desires` | `(person (kind content action plan))` | `content` | Holder wants the described condition or activity; not adoption or attainment. |
| `difference` | `(quantity quantity)` | `quantity` | The quality's licensed difference operation, preserving the point/change distinction. |
| `discussion` | `(group person)` | `action` | Group discusses the specified person; topic details and authority remain unknown. |
| `distribution` | `(support (many mass 1))` | `distribution` | Explicit complete finite distribution over closed enumerated support; no automatic normalization or inferred prior. |
| `emotion` | `(person (enum fear anger sadness joy guilt love) (kind content action decision) decision (enum felt anticipated))` | `content` | Attributed emotion kind, eliciting target, decision target and mode; no automatic reason or causal policy. |
| `expects` | `(person content)` | `content` | Holder's expectation, not a probability, fact or normative demand. |
| `habitual` | `(action)` | `content` | Action is described as customary or recurrent, not diagnosed as a learned habit. |
| `hypothetical` | `(content)` | `content` | Enclosed content is stipulated for a hypothetical situation, not observed. |
| `implementation` | `(person (kind action plan) content action)` | `content` | Committed cue-response plan serving an end; not a forecast, mere implication or observed execution. |
| `intends` | `(person (kind action plan) time)` | `content` | Future-directed intention with time target; no selection or execution implied. |
| `mass` | `((kind quantity object truth) probability)` | `mass` | Exact nonnegative probability of one support value; value and chance are different operands. |
| `means` | `((kind action plan) (kind action plan))` | `means` | First goal/activity is to be achieved by second method; ? method explicitly leaves how unresolved. |
| `measurement` | `(object dimension quantity)` | `content` | Attributed interpreted value of this subject's quality; the quality identity must match. |
| `not` | `(content)` | `content` | Negates the contained proposition; does not negate a reason or retract belief. |
| `occurs` | `(action time (enum occurred ongoing not-occurred unknown))` | `content` | Occurrence report separate from action content and intention; identities are local descriptions, not automatic event coreference. |
| `oppose` | `(content (kind content option))` | `content` | First content is a reason against target; not logical negation or automatic defeat. |
| `or` | `((many content 2))` | `content` | Alternative propositions, not a lottery or selected option. |
| `permission` | `(person person action (enum granted refused withdrawn unknown))` | `permission` | Scoped reported permission from authorizer to actor for action; not autonomous or institutionally valid consent by default. |
| `plan` | `((kind action plan) (many means 0))` | `plan` | Intended end plus described means links; plan content is neutral until attributed as intended. |
| `possibilities` | `((enum open closed) (many (kind quantity object truth) 0))` | `support` | Possible interpreted values with one quality and role; no probability implied. |
| `prediction-question` | `(person person decision)` | `content` | First person is asked to predict second person's resolution of the question; no answer or own intention inferred. |
| `prefer` | `(person option option)` | `content` | Reported strict preference for first over second; not a global ranking or selected result. |
| `range` | `(dimension number number)` | `support` | Closed possible values of a declared ratio or affine quality in its base unit. |
| `reference` | `(person dimension quantity time)` | `content` | Holder's interpreted reference value of this quality at this time. |
| `reject` | `(person object)` | `action` | Agent declines a specified offer/proposal object; not mere non-selection or absent evidence. |
| `requests` | `(person person action)` | `content` | Speaker requests addressee's described action; no pressure, authority or compliance inferred. |
| `requires` | `(option content)` | `content` | Source-stated necessary condition on option; separate from what is believed, preferred or selected. |
| `selected` | `(person option time)` | `content` | Reported adoption of this option; no resolver or completed action is required or inferred. |
| `sibling-of` | `(person person)` | `content` | First is a sibling of second; does not derive obligations, sex or consent. |
| `smoke` | `(person)` | `action` | Agent smokes; no occurrence or habit mechanism inferred. |
| `support` | `(content (kind content option))` | `content` | First content is given as a reason for target; not sufficient rule, proof or verified cause. |
| `temporal` | `(time (relations) time)` | `content` | Set of possible oriented interval relations; no calendar dates, probability or causal relation inferred. |
| `time` | `(phrase)` | `time` | Source-relative temporal anchor; the phrase supplies no inferred order. |
| `travel` | `(person place place)` | `action` | Agent moves from origin to destination; no transport mode or actual movement inferred. |
| `uncertain` | `(person object dimension support)` | `content` | Holder-scoped support for a subject's dimension; not a distribution over states. |
| `under` | `(content content)` | `content` | Conditional assertion: second content is qualified by first; no trigger execution. |
| `validity` | `(permission institution phrase truth)` | `content` | Reported validity under the named institution and rule version; rules are cited, not implemented or certified. |
| `visit` | `(person person place)` | `action` | Agent visits the second person at a place; action description, not occurrence. |
| `weight` | `(model content number?)` | `weight` | Model-specific valuation parameter for content, explicitly not a probability or degree of belief. |
| `witness` | `(person action)` | `action` | Person observes the specified activity; not choosing, consenting or controlling it. |

Additional checks: comparison endpoints must be distinct known objects/options; a requested/commanded/permitted action's known agent must equal its addressee/authorized actor. Closed alternatives need at least two options. All definitions and option bodies are checked, including recursive references. Measurement/reference quality identity, distribution exhaustiveness, homogeneous supports, exact probabilities, and nonnegative ratio support bounds are checked before queries execute. Probability queries cannot be applied to weights or unweighted supports.

Allen relations: before, meets, overlaps, starts, during, finishes, equal, after, met-by, overlapped-by, started-by, contains, finished-by. Query intersection preserves unresolved sets or returns conflict; it does not infer calendar order from time labels.
