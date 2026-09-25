"""Authored teaching text and visible DSL specimens. This file implements no DSL semantics."""

LESSONS = []


def lesson(slug, title, question, situation, terms, representation, operations, reading, edit,
           boundary, trace=None, source="Authored grammar control", sources=()):
    LESSONS.append(dict(slug=slug, title=title, question=question, situation=situation, terms=terms,
                        representation=representation.strip(), operations=operations.strip(),
                        reading=reading, edit=edit, boundary=boundary, trace=trace,
                        source=source, sources=list(sources)))


lesson("01_model_and_calls", "A model, a value, an operation",
    "How does a value acquire meaning and usable operations?",
    "A service request is urgent. To compare it with a routine request, we first declare what urgency means: routine < urgent < critical. A bare word or number would not supply that order.",
    [("decision-model / version", "A complete document and its grammar version; a model need not contain a decision yet."),
     ("dimension / ordinal", "Name a quality and list its labels from lower to higher."),
     ("value / bind", "Construct a value of that quality and give it a reusable name."),
     ("call / query", "Ask the first operand's interpretation to perform an operation; name the returned result.")],
    '''(dimension urgency "Service urgency" (ordinal routine urgent critical))
(bind request (value urgency urgent))
(bind baseline (value urgency routine))''',
    '''(query order (call compare request baseline))
(query request-value request)
(query missing-name misspelled-request)''',
    "Read `(call compare request baseline)` as: compare these two interpreted urgency values. It returns `greater`. `request` names a value; `urgency` names its interpretation. `bind` keeps a reusable result, while `query` displays one. The last query is `invalid` because its identifier is unbound—not because urgency is unknown. The trace shows that the urgency account supplied comparison.",
    "Change `urgent` to `routine` in the request binding, then rerun from the representation cell: `greater` should become `equal`. Repair `misspelled-request` to `request`: the invalid result should become the interpreted value. Rename `request` consistently and the comparison should stay unchanged.",
    "Execution checks this declared order. It does not establish that urgency has equal numerical steps or a ratio scale.", trace="order")

lesson("02_qualities_and_roles", "Positions, quantities and changes",
    "Why can two numbers with the same unit require different operations?",
    "A temperature changes from 10 °C to 20 °C. The temperatures are positions on an affine scale; their difference is a change. By contrast, a liquid volume is a ratio quantity with a meaningful zero.",
    [("affine", "Units specify scale and offset from a common base: C = 5/9 × F − 160/9."),
     ("ratio", "Units specify a positive scale and zero offset."),
     ("difference / shift", "Subtract two positions to obtain a change; apply a change to a position."),
     ("label", "Pass a literal parameter such as the unit F, rather than looking up an identifier named F.")],
    '''(dimension temperature "Ambient temperature" (affine (C 1 0) (F 5/9 -160/9)))
(dimension volume "Liquid volume" (ratio (mL 1 0) (L 1000 0)))
(bind cold (value temperature 10 C))
(bind warm (value temperature 20 C))
(bind water (value volume 250 mL))''',
    '''(bind change (call difference warm cold))
(query change-C change)
(query position-F (call convert warm (label F)))
(query change-F (call convert change (label F)))
(query reconstructed (call shift cold change))
(query litres (call convert water (label L)))
(query wrong-role (call shift cold warm))
(query temperature-ratio (call ratio warm cold))''',
    "20 °C becomes a position of 68 °F. The 10 °C change becomes an 18 °F change: offsets apply only to positions. Shifting 10 °C by the change reconstructs 20 °C. Volume converts to 0.25 L. Passing `warm` as the change is `invalid`; dividing temperature positions is `unsupported` by this account. A record containing only a number and a unit would miss these distinctions.",
    "Change `warm` to `(value temperature 68 F)`. The position should be equivalent, while its difference is now expressed in F. Replace the second operand of `wrong-role` with `change` to make that operation valid.",
    "These are mathematical transformations. None predicts the temperature produced by mixing two materials.")

lesson("03_domains_and_states", "A domain governs joint states",
    "How does a domain distinguish an unknown coordinate from one that does not apply?",
    "Hue applies to a chromatic surface. For a gray surface it is inapplicable. These are different from a colored surface whose hue has not been measured. The example uses a deliberately small projection of color.",
    [("angular", "A periodic quality; 359° and 1° are close across the seam."),
     ("domain / dimensions", "Declare which qualities are interpreted jointly."),
     ("requires", "Here, hue applies exactly when chroma is chromatic."),
     ("state / ? / na", "Give every joint coordinate, using unknown or inapplicable explicitly."),
     ("view", "Select a coordinate while retaining its quality and recording the lost context.")],
    '''(dimension chroma "Applicability of hue" (nominal achromatic chromatic))
(dimension hue "Circular hue" (angular 360 degree))
(domain color (dimensions chroma hue)
  (basis "Authored two-coordinate color projection")
  (requires hue (chroma chromatic)))
(bind gray (state color (source "Gray surface") (chroma achromatic) (hue na)))
(bind unknown-color (state color (source "Colored but unmeasured") (chroma chromatic) (hue ?)))
(bind red (state color (source "Measured surface") (chroma chromatic) (hue 359)))''',
    '''(query valid-gray (call valid gray))
(query gray-hue (call view gray (label hue)))
(query missing-hue-gap (call gap (call view unknown-color (label hue)) (value hue 1)))
(query seam-gap (call gap (call view red (label hue)) (value hue 1)))
(query contradictory-state
  (state color (source "Attempted control") (chroma achromatic) (hue 90)))''',
    "Gray is a valid joint state, but its hue view is `inapplicable`. The unmeasured colored surface produces `unknown`. The measured surface has a 2° gap from 1°, because hue is circular. Giving an achromatic surface a numerical hue is `invalid`. A plain pair of fields would not enforce that joint constraint.",
    "Change the unknown surface's hue from `?` to `1`; its gap should become zero. Repair the contradictory state by replacing `90` with `na`. Notice that substituting `?` there would still violate the declared applicability rule.",
    "The applicability rule is explicit. The runtime does not infer integrality or applicability merely from correlated observations.")

lesson("04_properties_and_evidence", "A property assesses possible values",
    "What does membership mean when an observation is only an interval?",
    "An authored sweetness scale runs from 0 to 10. This model calls the interval [6,10] sweet. An item measured only within [5,7] has possible values on both sides of that boundary.",
    [("measured", "A bounded coordinate with explicitly licensed comparison and numerical gaps."),
     ("space / finite-boxes", "An ambient combination of domains with finite region operations."),
     ("property / box", "A one-domain boundary, specified by allowed coordinate values."),
     ("description / values", "A particular item, time and evidence source, with possible coordinate values."),
     ("assess / refine", "Judge all possible values; or restrict them using additional accepted evidence.")],
    '''(dimension sweetness "Authored sweetness score" (measured 0 10 score))
(domain taste (dimensions sweetness) (basis "One-dimensional teaching projection"))
(space foods (domains taste) (regions finite-boxes))
(property sweet taste (in foods) (box (sweetness (interval 6 10))))
(property measured-seven taste (in foods) (box (sweetness (one 7))))
(property measured-four taste (in foods) (box (sweetness (one 4))))
(bind item (description foods (about "item A" "t0" "Initial interval measurement")
  (claims) (values (sweetness (interval 5 7)))))''',
    '''(query initial (call assess sweet item))
(bind measured (call refine measured-seven item (text "Accepted measurement at t0")))
(query after-measurement (call assess sweet measured))
(query original-retained (call assess sweet item))
(bind conflict (call refine measured-four item (text "Incompatible measurement at t0")))
(query contradictory-evidence (call assess sweet conflict))''',
    "The first assessment is `unresolved`: some possibilities are sweet and others are not. Refinement to 7 makes the new description `included`, while the original stays unresolved. Evidence for 4 conflicts with the original [5,7] and leaves an empty, `inconsistent` state. Testing only the interval midpoint would hide the initial uncertainty.",
    "Change the initial interval to `(interval 6 7)`: the first assessment should already be included. Change it to `(interval 2 4)`: it should be excluded, and refinement to 7 should conflict.",
    "Refinement changes knowledge about the same item and time. It does not change the item's sweetness or invent a probability distribution.")

lesson("05_region_composition", "Compose and forget constraints",
    "How do conjunction, disjunction and abstraction change a concept boundary?",
    "Consider objects described by color and size. Red and small impose different constraints. Their intersection requires both; their union permits either. Forgetting color should leave a size constraint.",
    [("intersect", "Retain possibilities that satisfy both regions."),
     ("union", "Retain either region exactly, including any gaps."),
     ("project", "Keep named whole domains and forget the others' constraints."),
     ("subset", "Ask whether one region is contained in another; retain a counterexample when it is not.")],
    '''(dimension color "Surface color category" (nominal red blue))
(dimension size "Authored size score" (measured 0 10 score))
(domain appearance (dimensions color) (basis "Color category in this control"))
(domain extent (dimensions size) (basis "Separate size coordinate"))
(space objects (domains appearance extent) (regions finite-boxes))
(property red appearance (in objects) (box (color (one red))))
(property small extent (in objects) (box (size (interval 0 3))))
(bind red-small (call intersect red small))
(bind red-or-small (call union red small))
(bind size-only (call project red-small (labels extent)))
(bind blue-small (description objects (about "object B" "t0" "Authored point")
  (claims) (values (color (one blue)) (size (one 2)))))''',
    '''(query conjunction (call assess red-small blue-small))
(query disjunction (call assess red-or-small blue-small))
(query forgotten-color (call assess size-only blue-small))
(query specialization (call subset red-small red))
(query abstraction-is-larger (call subset size-only red-small))''',
    "The blue small object is excluded from the intersection but included in the union and the projection. Red-small is a subset of red. The projected region is not a subset of red-small: forgetting color admits blue. Projection retains the ambient space; it does not recolor the observed object. A single bounding box would not generally preserve a disjoint union.",
    "Change the blue object's size from 2 to 8. It should then be excluded from the union and the size-only projection. Replace `(labels extent)` with `(labels appearance)` to forget size instead of color.",
    "These operations manipulate declared boundaries. Subset is a statement about those boundaries, not evidence that an actual object changed category.")

lesson("06_categories_and_expectations", "Category membership is not a default property",
    "Can something remain a bird when it does not fly?",
    "The control attributes BIRD to an animal and normally expects flight. PENGUIN is declared a subtype with a more specific contrary expectation. Neither default defines necessary bird membership.",
    [("concept / parents", "Declare a category and its attributed inclusion relationships."),
     ("boundary ?", "Leave its geometric membership boundary unavailable."),
     ("typical", "Attach a defeasible property expectation, not a necessary condition."),
     ("claims / identify / is-a", "Attribute a category, add an identification, and query its inclusion path."),
     ("expect", "Apply the most specific relevant default while respecting observations.")],
    '''(dimension flight "Flight capability at the described time" (nominal yes no))
(domain locomotion (dimensions flight) (basis "Restricted capability description"))
(space animals (domains locomotion) (regions finite-boxes))
(property flying locomotion (in animals) (box (flight (one yes))))
(property flightless locomotion (in animals) (box (flight (one no))))
(concept bird (in animals) (boundary ?) (parents) (typical (flying yes))
  (basis "Authored category and default"))
(concept penguin (in animals) (boundary ?) (parents bird) (typical (flying no))
  (basis "Authored subtype and more specific default"))
(bind animal (description animals (about "animal A" "t0" "Attributed bird")
  (claims bird) (values (flight ?))))''',
    '''(query bird-default (call expect animal flying))
(bind identified (call identify animal penguin (text "Later identification at t0")))
(query specific-default (call expect identified flying))
(query still-bird (call is-a identified bird))
(query geometric-membership (call assess bird identified))
(bind observed (call refine flightless animal (text "Observed inability to fly at t0")))
(query defeated-default (call expect observed flying))
(query observation-keeps-category (call is-a observed bird))''',
    "The initial expectation favors flight. The penguin identification supplies the more specific contrary expectation while preserving its bird inclusion path. Observed flightlessness defeats the original bird default without deleting BIRD. Geometric assessment remains `boundary-unavailable`: an attributed category is not a measured region. Treating a typical property as a necessary rule would wrongly erase membership.",
    "Change the initial value to `(one no)`. Predict that the first default will already be defeated while bird membership remains. Replace `penguin` with `bird` in `identify` to remove the more specific expectation.",
    "These are authored taxonomic assumptions and qualitative expectations. The operations infer neither a probability of flight nor a causal mechanism.")

lesson("07_geometry_and_prototypes", "Similarity needs a declared geometry",
    "Why can the nearest prototype change when the comparison context changes?",
    "An apple prototype has sweetness 8 and roundness 9. Item A matches sweetness but has roundness 1; item B matches roundness but has sweetness 3. Which is closer depends on the declared importance of the two domains.",
    [("prototype", "A stipulated representative point, distinct from a necessary boundary."),
     ("geometry", "Specify how licensed dimension gaps become a distance."),
     ("dimension-weights", "Give each dimension's normalization scale and weight."),
     ("domain-weights", "Give each domain's importance in this comparison context."),
     ("distance", "Compare descriptions or prototypes using that geometry; do not infer membership or preference.")],
    '''(dimension sweetness "Authored sweetness score" (measured 0 10 score))
(dimension roundness "Authored roundness score" (measured 0 10 score))
(domain taste (dimensions sweetness) (basis "Taste projection"))
(domain shape (dimensions roundness) (basis "Shape projection"))
(space fruits (domains taste shape) (regions finite-boxes))
(concept apple (in fruits) (boundary ?) (parents) (typical) (basis "Attributed category only"))
(bind center (prototype apple (source "Authored prototype")
  (values (sweetness (one 8)) (roundness (one 9)))))
(bind A (description fruits (about "item A" "t0" "Authored point")
  (claims) (values (sweetness (one 8)) (roundness (one 1)))))
(bind B (description fruits (about "item B" "t0" "Authored point")
  (claims) (values (sweetness (one 3)) (roundness (one 9)))))
(geometry balanced (in fruits) (within euclidean) (across additive)
  (domain-weights (taste 1) (shape 1))
  (dimension-weights (sweetness 1 1) (roundness 1 1)) (warrant "Equal domain salience"))
(geometry taste-focused (in fruits) (within euclidean) (across additive)
  (domain-weights (taste 3) (shape 1))
  (dimension-weights (sweetness 1 1) (roundness 1 1)) (warrant "Greater taste salience"))''',
    '''(query A-balanced (call distance balanced center A))
(query B-balanced (call distance balanced center B))
(query A-taste-focused (call distance taste-focused center A))
(query B-taste-focused (call distance taste-focused center B))
(query closeness-is-not-membership (call assess apple A))''',
    "With equal weights, A is distance 8 and B is distance 5. Tripling the taste weight leaves A at 8 but moves B to 15, reversing which is nearer. Each domain has one dimension, so within-domain distance is its absolute gap; across-domain distance is the weighted sum. The category boundary remains unavailable. A prototype alone would not specify either this geometry or membership.",
    "Change the taste-focused weight from 3 to 1: both geometries should agree. Change it to 8/5: the two distances should tie at 8. This changes a comparison context, not either observation.",
    "Scales, prototype and salience are stipulated for teaching. These distances establish neither a psychological similarity law nor a choice policy.")

lesson("08_relations_and_context", "A relation creates a contextual property",
    "What changes when the standard of adequacy changes?",
    "Reserves cover between three and five months of spending. A four-month interruption is the reference. Reserve coverage and interruption duration are distinct qualities, even though both use months.",
    [("relation / at-least", "Explicitly align a subject quality and a reference quality in named domains."),
     ("warrant", "State the basis for that alignment; common units alone are insufficient."),
     ("specialize", "Fix a reference value, producing a property of the subject quality."),
     ("assess / refine", "Judge the observations against the property, or restrict them using accepted evidence.")],
    '''(dimension reserve "Spending duration covered by reserves" (ratio (month 1 0)))
(dimension interruption "Reference interruption duration" (ratio (month 1 0)))
(domain reserves (dimensions reserve) (basis "Reserve coverage"))
(domain interruptions (dimensions interruption) (basis "Separate reference duration"))
(relation covers (at-least reserves reserve interruptions interruption)
  (warrant "Both base units use the same stipulated month convention"))
(bind observed (value reserve (interval 3 5) month))
(bind reference (value interruption 4 month))''',
    '''(bind adequate (call specialize covers reference))
(query current-assessment (call assess adequate observed))
(bind stricter (call specialize covers (value interruption 6 month)))
(query stricter-assessment (call assess stricter observed))
(query observation-retained observed)
(bind refined (call refine adequate observed (text "Hypothetical accepted evidence of coverage")))
(query evidence-refines refined)
(query same-unit-is-not-same-quality (call compare (value reserve 4 month) reference))''',
    "Specializing at four months produces the property reserve ≥ 4. The interval [3,5] is unresolved against it, but excluded against a six-month reference. Changing the reference leaves the observed interval intact. Accepted evidence of coverage instead narrows the interval to [4,5]. Direct comparison across the two quality identities is invalid; the explicitly warranted relation provides the connection.",
    "Change the initial reference from 4 to 2 months. The current assessment should become included and refinement should keep [3,5]. Predict that the separate six-month assessment will remain excluded.",
    "Context specialization changes a model parameter. Refinement changes an information state. Neither supplies a financial satisfaction policy.", trace="current-assessment")

lesson("09_process_predictions", "A prediction is not a world event",
    "What must be supplied before a transformation model can predict an outcome?",
    "A model predicts that pouring 250 mL conserves volume only if nothing is lost or added and material conditions stay fixed. Container height also depends on geometry that this model does not implement.",
    [("process / conserves", "Declare the interpreted quantity that this idealized process preserves."),
     ("requires / conditions", "Declare prerequisite names and supply yes, no or unknown evidence for each."),
     ("predict", "Produce a conditional result under the declared assumptions."),
     ("unimplemented", "Specify an operation's semantic contract while acknowledging that it has no implementation.")],
    '''(dimension volume "Liquid volume" (ratio (mL 1 0) (L 1000 0)))
(process pour (conserves volume)
  (requires no-loss no-addition same-material same-temperature same-pressure)
  (warrant "Authored ideal conservation model")
  (unimplemented height
    (requires "Volume and a vessel geometry model") (laws geometry-dependent)
    (effect world-process-prediction) (preserves process-evidence)
    (warrant "Vessel geometry is absent")))
(bind before (value volume 250 mL))
(bind checked (conditions (no-loss yes) (no-addition yes) (same-material yes)
  (same-temperature yes) (same-pressure yes)))
(bind uncertain (conditions (no-loss ?) (no-addition yes) (same-material yes)
  (same-temperature yes) (same-pressure yes)))''',
    '''(bind prediction (call predict pour before checked))
(query predicted-volume prediction)
(query missing-evidence (call predict pour before uncertain))
(query height (call height pour before))
(query prediction-as-measurement (call convert prediction (label L)))
(query original-volume before)''',
    "All-yes evidence gives a conditional 250 mL → 250 mL prediction, with `occurred` false. An unknown no-loss condition gives `unknown`; absent vessel geometry gives `unimplemented` for height. The prediction record cannot be passed to a quantity conversion as if it were a new measurement. Merely copying the initial value would conceal all these conditions.",
    "Change `(no-loss yes)` to `(no-loss no)` in `checked`: the prediction should become inapplicable, and its use as a measurement should be blocked. Repair the conversion by converting `before`, which is an actual interpreted quantity.",
    "The control supplies assumptions, not evidence that pouring occurred. A result from this model cannot replace an observation of a real transfer.")

lesson("10_observations_and_records", "Interpret a source record without losing its coding",
    "When is a survey number a magnitude, and when is it only a category code?",
    "The P0001 source row records income code 20 as '$60,000 to $74,999', 40 working hours, and unavailable adult count tagged y ('not available in this year'). This lesson uses those three fields; missing household size is not zero.",
    [("coded / scope partial", "Attach a source codebook without claiming to cover every survey code."),
     ("category", "Construct a codebook value without attributing it as anyone's observation."),
     ("observation / recorded / missing", "Preserve source, code, label or missing tag and reason."),
     ("record / fields / view", "Collect heterogeneous interpreted fields and inspect them without asserting an integral domain.")],
    '''(dimension income "Total family income"
  (coded ordinal (scope partial) (warrant "Increasing income brackets")
    (20 "$60,000 to $74,999") (23 "$110,000 to $129,999")))
(dimension hours "Reported working hours last week"
  (coded (ratio (hour 1 0) (minute 1/60 0)) (scope partial)
    (warrant "Explicitly decode reported hours; codes alone are not magnitudes")
    (40 "40" (value 40 hour))))
(dimension adults "Household adult count"
  (coded (ratio (person 1 0)) (scope partial) (warrant "No known adult count in this excerpt")))
(bind income-observation (observation income
  (source "P0001.json#/recorded_background/attributes/income16") (recorded 20 "$60,000 to $74,999")))
(bind hours-observation (observation hours
  (source "P0001.json#/recorded_background/attributes/hrs1") (recorded 40 "40")))
(bind adults-observation (observation adults
  (source "P0001.json#/recorded_background/attributes/adults") (missing "y" "not available in this year")))
(bind profile (record (source "P0001 source excerpt")
  (income income-observation) (hours hours-observation) (adults adults-observation)))''',
    '''(query income-field (call view profile (label income)))
(query income-order (call compare (call view profile (label income)) (category income 23)))
(query income-ratio (call ratio (call view profile (label income)) (category income 23)))
(query working-minutes (call convert (call view profile (label hours)) (label minute)))
(query missing-adults (call view profile (label adults)))
(query inconsistent-code (observation income (source "Attempted recoding") (recorded 20 "$110,000 to $129,999")))''',
    "Income compares as less than the higher bracket, but its ratio is unsupported. Working hours convert to 2400 minutes because the codebook explicitly maps the source label to a quantity. Adult count stays unknown with its y tag. The mismatched income code and label are invalid. Raw JSON preserves these strings, but does not by itself license the right operations.",
    "Change the comparison category from 23 to 20: the result should become equal. Repair the last query by changing code 20 to 23. If editing any recorded source value, treat your edit as a counterfactual, not a correction to the GSS row.",
    "This is a faithful three-field excerpt, not the complete profile or a reconstruction of the respondent's reasoning. The second income bracket is a comparison category, not another observation about P0001.",
    source="GSS P0001 source excerpt and the shared migrated codebook",
    sources=("corpus/R01/round-01/cases/P0001.json", "corpus/decision-v0.2/survey/P0001.dsl"))

lesson("11_decision_content", "Describe a choice without inventing a resolver",
    "How do interpreted data and meaningful alternatives enter a decision?",
    "In an authored household example, reserves cover five months. The offered answers are adequate and inadequate. A four-month reference permits a mathematical comparison, but no rule says how the person chooses an answer.",
    [("decision / subject / question", "Frame one choice and optionally retain its exact source question."),
     ("entity / information", "Name participants and attach interpreted information about them."),
     ("define / ref", "Name local content and refer to it; definitions alone are not assertions."),
     ("datum / quality", "Refer from decision content to an outer value binding or dimension."),
     ("alternatives / option / answer", "List open or closed options with interpreted meanings."),
     ("context / policy unknown", "Describe an outer source claim; explicitly retain a missing resolution procedure.")],
    '''(dimension reserve "Duration of spending covered" (ratio (month 1 0)))
(dimension adequacy "Offered coverage response" (ordinal inadequate adequate))
(bind observed (value reserve 5 month))
(decision coverage-question
  (subject "household reserve adequacy")
  (question coverage (text "Do these reserves cover the relevant interruption?") (source "Authored control"))
  (entity respondent person "respondent")
  (entity household object "household")
  (information (about household) observed)
  (define enough (>= (datum observed) (value reserve 4 month)))
  (alternatives closed
    (option yes (answer (value adequacy adequate)))
    (option no (answer (value adequacy inadequate))))
  (context (measurement (ref household) (quality reserve) (datum observed)))
  (policy unknown (basis "No source-grounded choice rule supplied")))''',
    '''(query question (call question coverage-question))
(query meanings (call alternatives coverage-question))
(query local-definition (call term coverage-question (label enough)))
(query comparison (call evaluate coverage-question (label enough)))
(query measurements (call occurrences coverage-question (label measurement)))
(query unresolved-choice (call resolve coverage-question))''',
    "`datum observed` crosses into the model's outer value scope. `ref household` stays in the decision's local namespace. The comparison is true, and the measurement remains an explicit reported context. The options carry adequacy values, not only suggestive names. Resolution is still unresolved: a true comparison does not silently select an answer. A definition is content, not a policy.",
    "Change the observed reserve from 5 to 2 months. The comparison should become false, while resolution stays unresolved. Rename the option IDs `yes` and `no`: their adequacy meanings should survive.",
    "The quantities and question are authored. Neither attached information nor mathematical truth proves what a person knew, believed, preferred or chose.")

lesson("12_actions_reasons_and_scope", "Preserve who did what and who believed it",
    "How can a reported choice coexist with unknown reasoning and no reported occurrence?",
    "In this authored account, a host requests a visit, permits it, and the visitor adopts that option. The visitor also believes the visit occurred. The account gives no resolution rule and no direct occurrence report. A separate commitment prescribes the visit when permission is given.",
    [("visit / requests / permission", "Represent the activity and its explicit participants and roles."),
     ("believes", "Keep a proposition inside its holder's attributed stance."),
     ("support / selected", "Represent a stated reason or an adopted option without turning it into a sufficient rule."),
     ("implementation / response", "Describe a cue-response commitment and query its prescription."),
     ("occurrences", "Retrieve outer reported contexts without flattening nested beliefs.")],
    '''(decision visit-choice
  (subject "visit or remain")
  (entity visitor person "visitor")
  (entity host person "host")
  (entity home place "host home")
  (define now (time "today"))
  (define trip (visit (ref visitor) (ref host) (ref home)))
  (define permit (permission (ref host) (ref visitor) (ref trip) granted))
  (define commitment (implementation (ref visitor) (ref trip) (ref permit) (ref trip)))
  (alternatives closed
    (option go (ref trip))
    (option remain (not (occurs (ref trip) (ref now) occurred))))
  (context (requests (ref host) (ref visitor) (ref trip)))
  (context (ref permit))
  (context (support (ref permit) (ref go)))
  (context (selected (ref visitor) (ref go) (ref now)))
  (context (believes (ref visitor) accepts (occurs (ref trip) (ref now) occurred)))
  (context (ref commitment))
  (policy unknown (basis "The account reports adoption, not its resolver")))''',
    '''(query request (call occurrences visit-choice (label requests)))
(query belief (call occurrences visit-choice (label believes)))
(query reported-occurrences (call occurrences visit-choice (label occurs)))
(query adopted-option (call occurrences visit-choice (label selected)))
(query prescribed-response (call response visit-choice (label commitment) (truth #t)))
(query recovered-resolution (call resolve visit-choice))''',
    "The request exposes the host, visitor and full visit relation. The believed event appears inside `believes`, while the outer occurrence query is empty. Adoption is represented by `selected`; reconstructing its resolution remains impossible. Permission as a supporting reason is not a sufficient choice rule. The commitment query returns a prescribed activity, not a new occurrence. A flattened event list would erase these differences.",
    "Change `requests` to `commands`; the request query should become empty, so change its operator too to inspect the directive. Change the response cue from `#t` to `#f`; its result should become inactive without deleting the reported choice.",
    "This is a theoretical scope control. Reported permission, belief and adoption are attributed content; none is independently verified by parsing or execution.")

lesson("13_uncertainty_and_probability", "Possible values are not probabilities",
    "What extra information turns an uncertainty description into a distribution?",
    "An authored model allows reserve coverage of four or six months. Those possibilities alone have no probabilities. A separate distribution supplies exact masses of one quarter and three quarters. A valuation weight is a different kind of object.",
    [("possibilities / range", "Describe possible interpreted states or an inclusive numeric support."),
     ("uncertain", "Attribute possible values to a holder for a subject's quality."),
     ("mass / distribution", "Assign exact probabilities to every state of a closed finite support."),
     ("weight", "Declare a model's valuation parameter, not a probability."),
     ("probability", "Query the declared distribution using a compatible interpreted state.")],
    '''(dimension reserve "Duration covered by reserves" (ratio (month 1 0) (year 12 0)))
(dimension response "Offered adequacy answer" (ordinal inadequate adequate))
(decision estimate
  (subject "uncertain reserve adequacy")
  (entity respondent person "respondent")
  (entity household object "household")
  (entity valuation model "valuation model")
  (define possible (possibilities closed (value reserve 4 month) (value reserve 6 month)))
  (define interval-support (range (quality reserve) 4 6))
  (define chances (distribution (ref possible)
    (mass (value reserve 4 month) 1/4) (mass (value reserve 6 month) 3/4)))
  (define importance (weight (ref valuation) (>= (value reserve 6 month) (value reserve 4 month)) 0.9))
  (alternatives closed
    (option yes (answer (value response adequate)))
    (option no (answer (value response inadequate))))
  (context (uncertain (ref respondent) (ref household) (quality reserve) (ref possible)))
  (policy unknown (basis "Support and probabilities do not specify a choice procedure")))''',
    '''(query possible-values (call term estimate (label possible)))
(query interval-values (call term estimate (label interval-support)))
(query six-month-chance (call probability estimate (label chances) (value reserve 1/2 year)))
(query absent-state (call probability estimate (label chances) (value reserve 5 month)))
(query unsupported-prior (call probability estimate (label possible) (value reserve 6 month)))
(query weight-is-not-probability (call probability estimate (label importance) (value reserve 6 month)))''',
    "Half a year identifies the same state as six months, so its probability is 0.75. Five months is not in this enumerated support, even though it belongs to the separate [4,6] range. Queries against the support alone or the valuation weight are invalid. The distribution's masses are stipulated, not inferred from a range, an importance score or equal ignorance.",
    "Change both masses to 1/2: the six-month result should become 0.5. Changing only one to 1/2 makes the total invalid and the representation cell should reject it. Restore a sum of one before running the operations again.",
    "An exact finite distribution is one supported uncertainty account. It does not establish the person's actual beliefs or prescribe an answer.")

lesson("14_policies_and_resolution", "An explicit policy computes a resolution",
    "When does an ordered rule set produce an answer, and when must it stop?",
    "An authored service policy handles critical requests as emergency, urgent requests with priority, and otherwise uses normal handling. The request is urgent. Each rule tests a licensed judgment and names an explicit alternative.",
    [("policy / basis", "Attribute a known resolver as hypothetical or reported; an absent resolver stays unknown."),
     ("rule / test / choose", "Test a Boolean, ordering or membership judgment and select a declared option when it matches."),
     ("otherwise", "Choose this option only after all preceding tests are known false."),
     ("resolve", "Return the computed option and meaning, visited checks, dependencies and source attribution."),
     ("unknown stopping", "An unresolved early guard prevents later rules and otherwise from supplying a definite answer.")],
    '''(dimension urgency "Request urgency" (ordinal routine urgent critical))
(dimension handling "Handling priority" (ordinal normal priority emergency))
(bind request (value urgency urgent))
(decision routing
  (subject "service handling priority")
  (entity requester person "requester")
  (information (about requester) request)
  (alternatives closed
    (option standard (answer (value handling normal)))
    (option sooner (answer (value handling priority)))
    (option immediate (answer (value handling emergency))))
  (policy (basis hypothesis "Authored ordered service policy")
    (rule critical-first (test (call compare request (value urgency critical)) equal) (choose immediate))
    (rule urgent-next (test (call compare request (value urgency urgent)) equal) (choose sooner))
    (otherwise standard)))''',
    '''(query result (call resolve routing))
(query reported-adoption (call occurrences routing (label selected)))
(query reported-events (call occurrences routing (label occurs)))''',
    "Urgent compared with critical is `less`, so the first equality test is false. Urgent compared with urgent is `equal`, so the second rule selects priority handling. The trace shows those two checks in order. No `selected` or `occurs` report is created. Keeping the rules inside the DSL makes the answer's dependence on judgments inspectable; option names alone cannot provide a policy.",
    "Change the request to `critical`: only the first rule should be visited. Change it to `routine`: both tests should be false and otherwise should select normal handling. Change it to `?`: resolution should stop at the first unknown guard, with no option.",
    "The policy is explicitly hypothetical. A computed resolution is neither evidence of human adoption nor proof that its proposed action occurred. This account supports ordered first-match rules, not arbitrary scoring or inferred decision procedures.", trace="result")
