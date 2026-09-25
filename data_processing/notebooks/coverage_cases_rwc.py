"""Reasoning with Concepts theory challenges using inspected local chapter PDFs."""
from coverage_cases_common import case, R

case('RWC',1,'Can similarity, category attribution, and inference be kept distinct?',
 'Chapter 1, §§1.1–1.6, especially four central quantities on pp. 8–12',
 'The book distinguishes similarity, typicality, diagnosticity and coherence. In this authored one-dimensional control, a known category member lies far from its supplied prototype. Distance is computable, but it does not cancel the category attribution or produce a probability. The coordinates are teaching assumptions, not human similarity measurements.',
 '''(dimension size "Stipulated perceived size" (measured 0 10 index))
(domain shape (dimensions size) (basis "One-dimensional teaching projection"))
(space things (domains shape) (regions finite-boxes))
(concept kind (in things) (boundary ?) (parents) (typical) (basis "Attributed category with no necessary size boundary"))
(bind center (prototype kind (source "Authored prototype") (values (size (one 2)))))
(bind item (description things (about "unusual member" "t0" "Authored category attribution")
 (claims kind) (values (size (one 9)))))
(geometry metric (in things) (within euclidean) (across additive)
 (domain-weights (shape 1)) (dimension-weights (size 10 1)) (warrant "Declared comparison metric"))
(query distance (call distance metric center item))
(query membership (call is-a item kind))
(query inferred-boundary (call assess kind item))
(query probability (call probability item))''',
 [R('Separate geometric distance, attributed membership and unspecified boundary','represented','distance / is-a / assess return different answers','The metric is stipulated, not psychologically validated'),
  R('Compute typicality, diagnosticity, coherence and general ampliative inference','partially represented','Distance/prototype ingredients only; probability unsupported','No automatic conversion from proximity to these other quantities')],
 'Does being far from the prototype mean the object is not in the category?',
 'No. Distance is 0.7 on the normalized teaching scale and the category attribution survives. An unspecified boundary cannot supply geometric membership. Probability has no meaning licensed by this description.',
 ('(size (one 9))','(size (one 2))'),
 'Distance becomes zero while the membership claim stays the same. Zero distance still does not give a probability or a diagnosticity score.',
 'A point, a prototype, and a separate category assertion suffice for this distinction. A single similarity number cannot carry all three meanings.',
 'The distinction motivating the book is preserved in this narrow control. The full repertoire of inference quantities remains absent. Do not interpret the authored metric as a recovered human conceptual space or a proof of the book’s explanatory claims.', ['C01','C03','C04'],trace_query='distance')

case('RWC',2,'Can a domain govern operations and joint applicability rather than merely group fields?',
 'Chapter 2, §§2.2–2.4, dimensions, domains and properties; pp. 14–16',
 'Color provides integral dimensions and circular hue. This authored control uses a chromatic/achromatic applicability flag: hue applies to chromatic states and is inapplicable for gray. The flag and numerical values are engineering controls inspired by the theory, not source observations. Joint validity and circular distance are tested separately.',
 '''(dimension hue "Circular hue" (angular 360 degree))
(dimension chroma "Hue applicability" (nominal chromatic achromatic))
(dimension brightness "Brightness coordinate" (ordered 0 1 index))
(domain color (dimensions chroma hue brightness) (basis "Bounded color account with explicit applicability")
 (requires hue (chroma chromatic)))
(bind red (state color (source "Authored surface") (chroma chromatic) (hue 359) (brightness 0.5 index)))
(bind gray (state color (source "Authored gray") (chroma achromatic) (hue na) (brightness 0.5 index)))
(query seam-gap (call gap (call view red (label hue)) (value hue 1)))
(query absent-hue (call view gray (label hue)))
(query illegal-gray (state color (source "Counterexample") (chroma achromatic) (hue 30) (brightness 0.5 index)))
(query physical-mix (call mix red gray))''',
 [R('Attach licensed operations and applicability to interpreted qualities','represented','Angular gap, domain requires, typed views','This is a bounded account, not a full color space'),
  R('Preserve integral domains with joint state constraints','represented','Invalid gray hue rejected; inapplicability retained','Integrality is attributed, not inferred by validation'),
  R('Support general geometry, dependencies, natural convex properties and learning','partially represented','Only conditional product state and angular account demonstrated','No color gamut, physical mixing, or learned domain construction')],
 'Is the gap from hue 359 to hue 1 equal to 358, and is gray’s hue merely unknown?',
 'The circular gap is 2. Gray’s hue is inapplicable, not a missing measurement. Giving gray an ordinary hue yields invalid, and mixing requires a physical account this domain does not supply.',
 ('(chroma achromatic) (hue na)','(chroma chromatic) (hue ?)'),
 'The former gray state becomes a chromatic state with unknown hue. Its view can carry ?; numeric operations then lack required information. This is different from inapplicability.',
 'Typed coordinates plus joint constraints and receiver-owned operations are adequate for this control. An untyped numeric record would permit invalid hue arithmetic and impossible joint states.',
 'The central operational-domain requirement works in this bounded example. General conceptual spaces, correlations, prototype formation and psychologically warranted metrics are not established. No source claim that chroma is itself an integral dimension is introduced.', ['C01','C02'],trace_query='seam-gap')

case('RWC',3,'Can a necessary region inclusion be distinguished from a defeasible expectation?',
 'Chapter 3, §§3.1–3.3, especially taxonomic/set relations and spatial prepositions on pp. 47–50',
 'Some lexical consequences follow from meaning, while expected features admit exceptions. In this authored control, tiny is defined as size 0–2 and small as size 0–5 on the same bounded scale. The necessary inclusion is a consequence of those definitions. These exact cutoffs are not the book’s psychological measurements.',
 '''(dimension size "Defined size coordinate" (ordered 0 10 unit))
(domain extent (dimensions size) (basis "One-dimensional lexical control"))
(space objects (domains extent) (regions finite-boxes))
(property tiny extent (in objects) (box (size (interval 0 2))))
(property small extent (in objects) (box (size (interval 0 5))))
(bind item (description objects (about "example" "t0" "Authored measurement")
 (claims) (values (size (one 1)))))
(query entailment (call subset tiny small))
(query tiny-instance (call assess tiny item))
(query small-instance (call assess small item))
(query landmark-reprofiling (call reprofile tiny))''',
 [R('Compute necessary inclusion under explicit region definitions','represented','subset and assess preserve the same space','Authored definitions, not learned word meanings'),
  R('Model relational lexical inference and spatial landmark reprofiling','not represented','reprofile unsupported','Finite boxes do not supply polar/landmark semantics or all lexical types')],
 'Could something satisfying the defined tiny boundary fail the defined small boundary?',
 'Not with these intervals: every point in 0–2 lies in 0–5. subset supplies an exact result, unlike a default that could be defeated. Spatial relational inferences require additional structures.',
 ('(box (size (interval 0 2)))','(box (size (interval 0 6)))'),
 'Now inclusion fails and the runtime can exhibit a counterexample beyond 5. The item at 1 remains in both; one agreeing example cannot prove universal inclusion.',
 'An interval-set inclusion check is sufficient here. Landmark relations require role-sensitive geometry, not a renamed interval.',
 'Necessary inclusion is faithfully illustrated and executed for finite regions. The actual spatial-preposition case and general lexical relation types remain outside the demonstration. This supports one mechanism, not coverage of lexical inference as a whole.', ['C05'],trace_query='entailment')

case('RWC',4,'Does using a supplied association demonstrate that the DSL learned knowledge-what?',
 'Chapter 4, §§4.3–4.6, especially pp. 55–62',
 'The chapter treats knowledge of what kinds are like as structured relationships rather than isolated propositions. This control supplies a fruit association: ripe is expected to be sweet. It then distinguishes using that association from discovering it from repeated observations. Fruit labels and the rule are authored examples.',
 '''(dimension ripeness "Attributed ripeness" (nominal unripe ripe))
(dimension taste "Observed taste" (nominal sour sweet))
(concept fruit (dimensions ripeness taste) (basis "Attributed fruit control")
 (expectation ripe-sweet (when ripeness ripe) (then taste sweet) (warrant "Authored association, not learned from this example")))
(bind sample (instance fruit (source "Authored observation") (ripeness ripe) (taste ?)))
(query prediction (call expect sample (label ripe-sweet)))
(query learned-relation (call learn sample))
(query unchanged-observation sample)''',
 [R('Use a declared relation to form a qualified expectation','represented','Nominal concept expectation with explicit warrant','No observed taste is written by expect'),
  R('Learn natural conceptual structure from observations and generalize','not represented','learn unsupported','No observation aggregation, convex generalization or empirical learning criterion')],
 'Does prediction change the observed taste from unknown to sweet?',
 'No. The expectation says sweet while unchanged-observation retains ?. The rule was supplied before the example; its successful use is not evidence that the DSL induced it.',
 ('(ripeness ripe) (taste ?)','(ripeness unripe) (taste ?)'),
 'The ripe-sweet trigger becomes inactive. This changes applicability, not the association’s learned strength or the fruit’s actual taste.',
 'A warranted conditional association plus an evidence record is sufficient for application. Learning needs a separate procedure and a collection of observations.',
 'Structured use of knowledge is represented, but acquisition of knowledge-what is not. The distinction between an authored association and a learned relation is preserved. The source’s claims about natural concepts cannot be established with a single stipulated rule.', ['C03','C06','C08'])

case('RWC',5,'Can a more specific category defeat a default while preserving the earlier knowledge state?',
 'Chapter 5, §§5.2–5.5 and 5.9, expectation ordering and nonmonotonic inference',
 'Expectations can be withdrawn when more specific information arrives. This control attributes a bird, then identifies it as a penguin, and separately supplies evidence that it cannot fly. Bird and penguin defaults are authored categorical realizations; they do not implement the book’s typicality-derived ordering.',
 '''(dimension flight "Flight capability" (nominal yes no))
(domain locomotion (dimensions flight) (basis "Nominal capability account"))
(space animals (domains locomotion) (regions finite-boxes))
(property flying locomotion (in animals) (box (flight (set yes))))
(property grounded locomotion (in animals) (box (flight (set no))))
(concept bird (in animals) (boundary ?) (parents) (typical (flying yes)) (basis "Authored bird expectation"))
(concept penguin (in animals) (boundary ?) (parents bird) (typical (flying no)) (basis "Authored more specific exception"))
(bind first (description animals (about "animal" "t0" "Bird attribution") (claims bird) (values (flight ?))))
(bind specific (call identify first penguin (text "Later identification of same animal")))
(bind observed (call refine grounded first (text "Direct flight evidence")))
(query default (call expect first flying))
(query specific-default (call expect specific flying))
(query observed-defeat (call expect observed flying))
(query retained-parent (call is-a specific bird))
(query original (call expect first flying))
(query learned-ordering (call expectation-order first))''',
 [R('Preserve default, specific exception, observation and immutable predecessor','represented','identify / refine / expect / is-a','Specificity is the runtime policy, not a learned typicality ordering'),
  R('Derive graded expectation ordering and revise beliefs globally','partially represented','Qualitative defeat works; expectation-order unsupported','No general expectation ranking, strength or belief retraction')],
 'Does learning penguin mean the animal is no longer a bird?',
 'No. The inherited category claim remains; the more specific flight default overrides the ancestor. Direct evidence separately defeats the original bird default. The original binding still has its original expectation.',
 ('(typical (flying no))','(typical (flying yes))'),
 'The specific default now agrees with the bird default, while the direct nonflight observation still defeats it. Changing a conceptual commitment is different from changing evidence.',
 'An explicit default hierarchy plus an evidence record handles this control. The book’s graded, content-derived expectation ordering needs richer semantics.',
 'Default specificity and observation precedence are genuinely executable. The example does not reproduce the book’s typicality-derived ordering, treatment of linguistic “but,” or general belief revision. This is partial coverage of the chapter’s mechanism, not the entire theory.', ['C06'],trace_query='specific-default')

case('RWC',6,'Can a generic survive exceptions without becoming a universal or a probability?',
 'Chapter 6, §§6.1–6.5 and 6.7, pp. 85–102; ducks laying eggs and diagnostic generics',
 '“Ducks lay eggs” illustrates why generic meaning is not simply an all-members claim. This attempted encoding treats egg laying as a typical duck property, then describes a duck that does not lay eggs. It can preserve membership and defeasible expectation, but loses the relevant subgroup, communicative context, and the distinction between property and diagnostic generics.',
 '''(dimension eggs "Whether this individual lays eggs" (nominal yes no))
(domain reproduction (dimensions eggs) (basis "Restricted individual description"))
(space animals (domains reproduction) (regions finite-boxes))
(property lays-eggs reproduction (in animals) (box (eggs (set yes))))
(concept duck (in animals) (boundary ?) (parents) (typical (lays-eggs yes))
 (basis "Attempted generic-as-default encoding; incomplete generic semantics"))
(bind individual (description animals (about "duck" "t0" "Authored nonlaying individual")
 (claims duck) (values (eggs (one no)))))
(query remains-duck (call is-a individual duck))
(query individual-default (call expect individual lays-eggs))
(query generic-strength (call generic-strength individual))
(query prevalence (call probability individual))''',
 [R('Allow an exception without deleting a category attribution','represented','is-a remains true; observed default is defeated','This is a default mechanism, not a full generic interpretation'),
  R('Represent generic, universal, statistical and normative claims distinctly','partially represented','Only a default proxy; no generic claim constructor','Relevant subgroup, kind-level claim and normative scope missing'),
  R('Evaluate diagnosticity relative to a contrast class','not represented','generic-strength/probability unsupported','No diagnostic contrast classes or graded generic account')],
 'Does this individual’s failure to lay eggs refute the category attribution or settle the generic?',
 'Neither. It defeats the individual default and preserves duck membership. That result alone does not assess the kind-level generic or assign a prevalence.',
 ('(eggs (one no))','(eggs (one yes))'),
 'The individual default becomes confirmed. One confirming instance still does not establish the generic’s strength, prevalence or diagnosticity.',
 'A kind-level generic record with context, relevant subgroup and contrast class is more faithful than a default copied to every individual.',
 'The proxy is useful for teaching exceptions but fails as a complete generic translation. The source’s low-prevalence and diagnostic examples show why default application alone is insufficient. Do not treat either confirmation or defeat here as the book’s generic-acceptance judgment.', ['C04','C07'],kind='book-example-fragment')

case('RWC',7,'Can exact region union substitute for the convex generalization used in induction?',
 'Chapter 7, §§7.4–7.5, especially p. 110 and pp. 129–131',
 'The chapter relates induction to premise diversity, similarity, and geometric coverage. This authored one-dimensional control has premise regions 0–1 and 3–4 and a target region 1.5–2.5 between them. Exact union leaves a gap; convex generalization would fill it. These coordinates are not the vase experiment’s data.',
 '''(dimension shape "Stipulated shape coordinate" (measured 0 4 index))
(domain form (dimensions shape) (basis "One-dimensional induction control"))
(space vessels (domains form) (regions finite-boxes))
(bind left (region vessels (box (shape (interval 0 1)))))
(bind right (region vessels (box (shape (interval 3 4)))))
(bind target (region vessels (box (shape (interval 1.5 2.5)))))
(bind observed-union (call union left right))
(query contained (call subset target observed-union))
(query generalization (call convex-hull left right))
(query induction-strength (call induction-strength left right target))''',
 [R('Preserve premise regions and distinguish union from interpolation','represented','Exact union and subset counterexample','Target coordinates and one-dimensional geometry are stipulated'),
  R('Compute convex generalization and property-specific induction strength','not represented','convex-hull and induction-strength unsupported','No projected property, premise aggregation or induction contract'),
  R('Adopt the exact derivation from equation 7.1 to 7.2','source unresolved','Earlier critical review records a derivation concern','No disputed formula is silently implemented or endorsed')],
 'Is a target between two premise regions necessarily inside their union?',
 'No. The exact union retains two disjoint intervals, so containment fails. Filling the middle would require a different operation and a justification for generalization, not a fix to union.',
 ('(shape (interval 1.5 2.5))','(shape (interval 0.2 0.8))'),
 'The new target is within the left premise and hence the union. This proves set inclusion under the control, not that an unspecified biological property can be inferred with certainty.',
 'A geometric induction record needs premise categories, projected property, target, distance/betweenness and an attributed strength rule. Exact sets alone are insufficient.',
 'The existing operation correctly refuses to fill an unobserved gap. The inductive step is missing, and the source’s exact score derivation has an unresolved review concern. A successful subset result must not become a numerical induction probability.', ['C08'],trace_query='contained')

case('RWC',8,'Can a part–whole analogy be computed from typed names alone?',
 'Chapter 8, pp. 133–135 and §§8.6–8.8; foot–leg and hand–arm illustration',
 'The source’s foot:leg :: hand:arm illustration depends on a part–whole relationship. A liver:stomach completion does not preserve that relation. The attempted DSL stores part and whole in named record fields. It exposes how that storage lacks a checked anatomical relation or an analogy-mapping operation.',
 '''(dimension anatomy "Anatomical item identity" (nominal foot leg hand arm liver stomach))
(bind source-pair (record (source "RWC proportional analogy")
 (part (value anatomy foot)) (whole (value anatomy leg))))
(bind candidate (record (source "RWC corresponding pair")
 (part (value anatomy hand)) (whole (value anatomy arm))))
(bind foil (record (source "RWC contrasting pair")
 (part (value anatomy liver)) (whole (value anatomy stomach))))
(query source-roles source-pair)
(query target-roles candidate)
(query object-equality (call equal (call view candidate (label part)) (call view source-pair (label part))))
(query correspondence (call analogize source-pair candidate foil))''',
 [R('Retain objects in distinguishable source/target role positions','partially represented','Record fields named part and whole','Names do not assert or validate a part–whole relation'),
  R('Search and verify a relation-preserving analogy','not represented','analogize unsupported','No structural mapping, projection, salience selection or domain correspondence')],
 'Does unequal object identity make foot-to-hand an invalid analogy?',
 'No. object-equality is false because hand and foot differ. Analogy instead asks whether the relationship to leg/arm is preserved. That relationship is not implemented by naming record fields.',
 ('(whole (value anatomy arm))','(whole (value anatomy stomach))'),
 'The nonsensical hand–stomach candidate is still accepted as a record. It remains distinct data, but the runtime has no part–whole contract to reject it or compare analogical quality.',
 'A relation graph with typed roles and a mapping preserving edges is the simplest adequate baseline. Scalar equality and proximity cannot replace it.',
 'The objects and intended role labels survive, while the source’s decisive relational meaning is lost. This attempted program is rejected as a complete analogy representation despite successful parsing. General relation semantics are required before an analogy solver.', ['C09'],kind='book-example-fragment')

case('RWC',9,'Can correlated properties become a coherence model merely by sharing a domain?',
 'Chapter 9, §§9.2–9.3, strawberry example pp. 163–166; conclusion pp. 175–176',
 'The strawberry example interprets correlated color, taste, and size through principal components. This control uses three authored paired points (1,1), (2,2), (3,3) to expose the covariance requirement. They are not recovered strawberry observations. Grouping coordinates or computing distance does not estimate covariance or establish a ripeness cause.',
 '''(dimension color "Authored color coordinate" (measured 0 4 index))
(dimension taste "Authored taste coordinate" (measured 0 4 index))
(domain profile (dimensions color taste) (basis "Teaching coordinate grouping; psychological integrality not claimed"))
(bind first (state profile (source "Authored point") (color 1 index) (taste 1 index)))
(bind second (state profile (source "Authored point") (color 2 index) (taste 2 index)))
(bind third (state profile (source "Authored point") (color 3 index) (taste 3 index)))
(query paired-point first)
(query third-point third)
(query view (call view second (label taste)))
(query covariance (call covariance first second third))
(query coherence (call coherence first second third))''',
 [R('Preserve paired qualities and their interpretation','represented','Three joint states, attributed views','The grouping is authored, not inferred integrality'),
  R('Estimate covariance, principal components and conceptual coherence','not represented','covariance/coherence unsupported','No dataset, centering/scale convention, eigenstructure or learned transform'),
  R('Treat all proposed coherence consequences as established','source unresolved','Prior review records centering and stronger-claim concerns','Formula and causal interpretation need separate scrutiny')],
 'Has the domain declaration learned that color and taste covary?',
 'No. It validates the stipulated coordinate meanings and groups each point. The external reference below computes a centered covariance matrix; the DSL cannot perform that operation.',
 ('(color 3 index) (taste 3 index)','(color 3 index) (taste 1 index)'),
 'The last point changes, so a covariance estimator should change its result. The DSL still reports unsupported; the independently shown source-control calculation is not a hidden completion of that query.',
 'A dataset plus explicit centering, scaling, covariance and PCA operations is adequate. A domain declaration alone does not represent a statistical model.',
 'Coordinate storage works, but the chapter’s principal-component account does not. The covariance baseline is an authored mathematical control with stated conventions and no claim of causation. Existing concerns about the theory’s stronger claims remain unresolved.', ['C02','C10'],
 baseline_code='points = [(1,1),(2,2),(3,3)]  # Authored reference, not a source dataset or DSL output.\nmeans = [sum(p[j] for p in points)/len(points) for j in range(2)]\ncovariance = [[sum((p[i]-means[i])*(p[j]-means[j]) for p in points)/(len(points)-1) for j in range(2)] for i in range(2)]\nprint("Sample covariance, centered, n−1 divisor:", covariance)\nprint("For this matrix the eigenvalues are 2 and 0; the first component captures all variance.")')

case('RWC',10,'Can a category persist through surface variation without asserting a hidden essence as fact?',
 'Chapter 10, §§10.2–10.7, especially pp. 178–180 and 191–192',
 'Psychological essentialism concerns an agent treating a kind as having an underlying nature despite surface changes. The book proposes a latent-component account. This authored control preserves a dog attribution when appearance is atypical. It cannot represent the agent’s belief in an essence or infer a causal mechanism from that attribution.',
 '''(dimension coat "Observed coat appearance" (nominal ordinary altered))
(domain appearance (dimensions coat) (basis "Restricted surface description"))
(space animals (domains appearance) (regions finite-boxes))
(property ordinary appearance (in animals) (box (coat (set ordinary))))
(concept dog (in animals) (boundary ?) (parents) (typical (ordinary yes))
 (basis "Attributed kind; surface appearance not a necessary identity condition"))
(bind animal (description animals (about "animal" "after appearance change" "Authored dog attribution")
 (claims dog) (values (coat (one altered)))))
(query kind (call is-a animal dog))
(query expectation (call expect animal ordinary))
(query latent-essence (call essence animal))''',
 [R('Separate kind attribution from an atypical surface property','represented','is-a survives; expectation defeated','Attribution is supplied, not an inferred biological identity'),
  R('Represent perceived essence, latent structure and causal claims distinctly','not represented','essence unsupported','No essence placeholder belief, latent component or causal model')],
 'Does an unusual coat remove the dog attribution or establish a hidden cause?',
 'Neither. The attribution remains and the ordinary-appearance expectation is defeated. There is no derivation of biological identity or latent structure.',
 ('(claims dog)','(claims)'),
 'Without the source attribution, is-a can no longer establish dog membership from appearance alone. A category label was carrying knowledge, not reporting a discovered essence.',
 'A kind attribution with separately scoped agent beliefs and observed properties is adequate for the psychological claim. A latent statistical model is another distinct object.',
 'The surface/identity distinction is supported narrowly. The explanation of essentialist cognition and proposed principal components are missing. Replacing an essence with a named category would lose the central claim, so this notebook records a fragment rather than full chapter coverage.', ['C03','C10'])

case('RWC',11,'Does reusing one representation across operations demonstrate a unified reasoning system?',
 'Chapter 11, §§11.1–11.2, pp. 193–198',
 'The conclusion proposes common conceptual resources for multiple kinds of reasoning, while leaving implementations and empirical comparison open. This control uses one concept space for membership, a default, and a failed analogy request. It tests compositional reuse without treating shared data as evidence that every reasoning operation exists.',
 '''(dimension sweetness "Stipulated sweetness coordinate" (measured 0 1 index))
(domain taste (dimensions sweetness) (basis "Teaching taste projection"))
(space fruit-space (domains taste) (regions finite-boxes))
(property sweet taste (in fruit-space) (box (sweetness (interval 0.6 1))))
(concept apple (in fruit-space) (boundary ?) (parents) (typical (sweet yes)) (basis "Authored apple attribution"))
(bind fruit (description fruit-space (about "fruit" "t0" "Authored attributed apple")
 (claims apple) (values (sweetness (one 0.8)))))
(query property-membership (call assess sweet fruit))
(query category-attribution (call is-a fruit apple))
(query expectation (call expect fruit sweet))
(query analogy (call analogize fruit))
(query learn (call learn fruit))''',
 [R('Reuse interpreted concepts and observations across compatible operations','represented','assess / is-a / expect share one description','These operations answer distinct questions'),
  R('Unify induction, analogy, generics, coherence and learning computationally','not represented','analogize/learn unsupported; earlier chapter gaps remain','Shared storage is not shared complete inference semantics'),
  R('Validate explanatory or predictive superiority to other models','not represented','No comparative empirical experiment','Runtime conformance and human prediction are different evidence')],
 'Does three successful queries mean the whole theoretical framework is implemented?',
 'No. Membership, attribution and expectation are distinct supported operations; analogy and learning remain unsupported. The result says nothing about predictive superiority to Bayesian or neural alternatives.',
 ('(sweetness (one 0.8))','(sweetness (one 0.3))'),
 'The property assessment changes and the default is defeated, while the attributed apple category remains. Explain why those results should disagree without being inconsistent.',
 'A typed shared description with independent, warranted functions is an adequate baseline. More functions need their own meanings, applicability and evidence.',
 'The reusable representation is a real strength, but this control confirms the book’s main implementation pressure rather than closing it. The existing DSL lacks several central operations and no human prediction experiment was run. Shared syntax alone is insufficient for the claimed unification.', ['C01','C04','C06','C08','C09','C10'])
