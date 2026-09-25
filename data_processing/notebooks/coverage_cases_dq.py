"""Decision Quality chapter challenges, reviewed against the 2016 EPUB."""
from coverage_cases_common import case, R

case('DQ',1,'Can a favorable belief, an adopted choice, and an actual outcome remain distinct?',
 'Chapter 1, Key Points to Remember and opening discussion of decisions versus outcomes',
 'The book separates decision quality from the outcome that follows. This control concerns an investor accepting an offer: adoption is reported, success is only believed, and no execution report is supplied. These people and this offer are authored, not a case from the book.',
 '''
(decision investment
 (subject "investment offer")
 (entity investor person "investor") (entity offer object "investment offer")
 (define purchase (accept (ref investor) (ref offer)))
 (alternatives closed (option invest (ref purchase))
   (option decline (reject (ref investor) (ref offer))))
 (context (selected (ref investor) (ref invest) (time "decision day")))
 (context (believes (ref investor) accepts
   (occurs (ref purchase) (time "later") occurred)))
 (policy unknown (basis "Control supplies adoption, not a decision procedure")))
(query adoption (call occurrences investment (label selected)))
(query belief (call occurrences investment (label believes)))
(query actual-events (call occurrences investment (label occurs)))
(query recommendation (call resolve investment))''',
 [R('Keep adoption, belief, and occurrence separate','represented','selected / believes / occurs; adoption and actual-events queries','No inference from adoption to execution'),
  R('Evaluate decision-time quality independently of outcome','partially represented','Unknown policy preserves absent reasoning','No complete six-requirement appraisal or causal account of outcomes')],
 'Will actual-events contain the occurrence nested inside the belief?',
 'No. The belief retains its nested event, while actual-events is empty because occurrences inspects outer scope only. Adoption is separately retained. Resolution stays unresolved: a reported selection does not supply its reasoning.',
 ('(context (believes (ref investor) accepts\n   (occurs (ref purchase) (time "later") occurred)))','(context (occurs (ref purchase) (time "later") occurred))'),
 'Now an occurrence is explicitly reported, so actual-events gains one entry. This is a changed source claim, not a correction inferred from confidence.',
 'A typed record with separate adopted, believed, and occurred fields is sufficient for this narrow distinction; the DSL adds scoped nesting and a reusable outer-scope query.',
 'The control preserves the chapter’s central temporal distinction. It supplies neither a good-quality judgment nor actual financial success. The adopted action is not a realized investment payoff. A full case needs the decision-time alternatives, evidence, values, and execution account; no outcome-based quality score is justified.', ['D08'],trace_query='actual-events')

_qualities=['frame','alternatives','information','values','reasoning','commitment']
_dq2='''(dimension appraisal "Whether further work is worthwhile" (ordinal improve sufficient))
(dimension next-step "Next appraisal action" (nominal improve stop))
'''
_dq2+='\n'.join(f'(bind {x} (value appraisal {"improve" if x=="alternatives" else "sufficient"}))' for x in _qualities)
_dq2+='''
(decision review
 (subject "six requirement appraisal")
 (alternatives closed (option revise (answer (value next-step improve)))
   (option finish (answer (value next-step stop))))
 (policy (basis hypothesis "Authored qualitative weak-link control, not a book rating scale")
'''
_dq2+='\n'.join(f'  (rule check-{x} (test (call compare {x} (value appraisal sufficient)) less) (choose revise))' for x in _qualities)
_dq2+='''
  (otherwise finish)))
(query next-action (call resolve review))
(query inappropriate-average (call mean frame alternatives information values reasoning commitment))'''
case('DQ',2,'Can a weak requirement stop closure even when the others are sufficient?',
 'Chapter 2, Key Points to Remember',
 'DQ requires all six requirements to be developed until more effort is not worthwhile. In this authored control, five appraisals are sufficient and alternatives still need work. The two-level scale is our simplifying interpretation, not the book’s percentage slider.',_dq2,
 [R('Preserve all six separate appraisals','represented','Six interpreted values and six ordered guards','The appraisals themselves are stipulated'),
  R('Prevent strong components from compensating for a weak one','represented','next-action resolves revise at check-alternatives','This tests a supplied closure rule, not the validity of appraisals'),
  R('Determine whether improvement is worth its cost','not represented','No assessment of marginal improvement cost/value','No supplied general appraisal or value-of-effort operation')],
 'Does five sufficient plus one improve permit stopping?',
 'The first guard is false; check-alternatives is true and selects revise. Averaging ordinal labels returns unsupported. That protects the scale meaning but does not itself judge the quality of the alternatives.',
 ('(bind alternatives (value appraisal improve))','(bind alternatives (value appraisal ?))'),
 'An unknown appraisal stops resolution as unresolved; the otherwise branch cannot silently count missing evidence as sufficient.',
 'A six-field record plus an explicit all-sufficient test is the simplest baseline. The DSL additionally exposes ordered checks and prevents averaging this ordinal account.',
 'All six named components survive as separate inputs. The cost-benefit stopping assessment is compressed into authored labels, so this is only a partial chapter account. Unknown handling is faithful to the absence of an appraisal; it is not the authors’ specified algorithm.', ['D07'],trace_query='next-action')

case('DQ',3,'Can the effort chosen for a decision depend on an explicit diagnosis?',
 'Chapter 3, Designing the Decision Process through Diagnosis; Key Points to Remember',
 'The chapter diagnoses magnitude, organizational and analytical complexity, content challenges, and traps. This control isolates organizational complexity: a high-complexity case routes to dialogue. That one-rule policy is an authored teaching simplification; it is not the book’s complete process-selection prescription.',
 '''(dimension complexity "Organizational complexity" (ordinal low high))
(dimension process-type "Chosen process" (nominal appraisal dialogue))
(bind diagnosis (value complexity high))
(decision route
 (subject "deliberation process")
 (alternatives closed (option short (answer (value process-type appraisal)))
   (option extended (answer (value process-type dialogue))))
 (policy (basis hypothesis "Illustrative complexity rule")
  (rule complex (test (call compare diagnosis (value complexity high)) equal) (choose extended))
  (otherwise short)))
(query process (call resolve route))
(query diagnose-automatically (call diagnose diagnosis))''',
 [R('Attribute a diagnosis and select an explicit process','represented','complexity value, hypothesis policy, process query','Only one stipulated diagnostic dimension is demonstrated'),
  R('Represent a decision agenda with dependencies and effort costs','not represented','No agenda/scheduling object or operation','Other diagnosis dimensions and process suitability remain untested')],
 'Is choosing dialogue evidence that the runtime diagnosed complexity?',
 'No. It compares an already supplied diagnosis and follows one explicit rule. diagnose is unsupported on this ordinal value. The result records a hypothetical policy and does not authorize the process.',
 ('(bind diagnosis (value complexity high))','(bind diagnosis (value complexity low))'),
 'The guard becomes false and the short appraisal path is selected. Explain why this demonstrates conditional routing, not psychological diagnosis.',
 'A lookup table from supplied diagnosis to process works equally well here. A real agenda also needs decision dependencies, owners, and deadlines.',
 'The program preserves a diagnostic input and an attributed prescription. It omits four dimensions and every agenda dependency; the chapter is not covered by a single route. Retain the fragment and specify an agenda and diagnosis contract before adding an automatic process recommender.', ['D07'])

case('DQ',4,'Can expanding the frame expose alternatives excluded by the first question?',
 'Chapter 4, The House Decision; Developing an Appropriate Frame; The Decision Hierarchy (figure 4.2)',
 'Carl and Leitha’s initial home-improvement problem broadens to the best living situation for the next five to ten years, within ten miles, with a joint decision within three months. The fragment retains two questions and the remodel/move distinction. It cannot give the geographic, horizon, joint-authority, and hierarchy relationships their full structure.',
 '''(dimension housing "Housing course" (nominal repaint remodel move))
(decision narrow
 (subject "home improvement")
 (question repaint-question (text "What improvements should we make to the house?") (source "Paraphrase of DQ chapter 4"))
 (alternatives open (option repaint (answer (value housing repaint))))
 (policy unknown (basis "Initial frame only")))
(decision broader
 (subject "best living situation")
 (question living-question (text "What living situation is best for the next five to ten years?") (source "Paraphrase of DQ chapter 4"))
 (alternatives open (option remodel (answer (value housing remodel)))
   (option move (answer (value housing move))))
 (policy unknown (basis "No resolver extracted")))
(query before (call alternatives narrow))
(query after (call alternatives broader))
(query frame (call question broader))
(query hierarchy (call hierarchy broader))''',
 [R('Retain differing questions and alternative sets','represented','Two decisions, question and alternatives inspection','Question text alone is not a structured frame'),
  R('Structure givens, focus decisions, and deferred decisions','not represented','hierarchy has no decision-owned contract','Joint authority, three-month deadline and ten-mile constraint omitted')],
 'Does an open list with one option claim that no other housing choices exist?',
 'No. Open preserves incomplete enumeration. The broader question exposes remodel and move. hierarchy returns unsupported; naming two decisions does not encode their frame-refinement relationship.',
 ('(alternatives open (option repaint','(alternatives closed (option repaint'),
 'The narrow decision now rejects construction because a closed choice requires at least two options. Restore open; it accurately marks the fragment’s incomplete enumeration.',
 'A frame record with purpose, scope, joint owners, deadline, and given/current/deferred links is more faithful than a long question string.',
 'The book’s reframe is recognizable, but most frame constraints remain in this notebook’s source account, not in DSL operands. This is a source-grounded fragment, not a complete house-decision representation. Adding constraints as prose would conceal the same loss.', ['D01','D02'],kind='book-example-fragment')

case('DQ',5,'Can a strategy table become a composed alternative instead of a suggestive label?',
 'Chapter 5, opening office-move case and The Strategy Table (figure 5.2)',
 'SDG compares remaining on Sand Hill Road, renovating downtown Palo Alto space, and moving to ready space in Foster City. The strategies combine location, renovation, and occupancy choices. This fragment retains whole alternative identities; it deliberately exposes the absence of composition and compatibility checks.',
 '''(dimension strategy "Office strategy identity" (nominal sand-hill palo-alto foster-city))
(decision offices
 (subject "office location strategy")
 (alternatives closed
  (option stay (answer (value strategy sand-hill)))
  (option downtown (answer (value strategy palo-alto)))
  (option ready-space (answer (value strategy foster-city))))
 (policy unknown (basis "The office narrative does not supply an executable selection rule")))
(query candidates (call alternatives offices))
(query recommendation (call resolve offices))
(query composed-strategies (call compose-alternatives offices))''',
 [R('Enumerate distinct whole alternative identities','represented','Three typed strategy values','Labels do not contain renovation and occupancy commitments'),
  R('Compose compatible choices and assess meaningful diversity','not represented','compose-alternatives unsupported; no component links','Feasibility, cost changes, moving twice, and occupancy differences lost')],
 'Does recognizing three option names demonstrate that the strategy table is represented?',
 'No. candidates exposes names and values only. Resolution stays unknown and composition is unsupported. The important difference is between alternative identity and its constituent commitments.',
 ('(alternatives closed','(alternatives open'),
 'The options stay the same but their scope becomes open: the model no longer claims that this is the complete set. This does not add the missing strategy components.',
 'A table of location × renovation × occupancy plus explicit incompatible combinations is the simplest adequate alternative.',
 'All three locations survive, but the point of the book’s table—combining related choices into executable courses—is missing. This is an inadequate full-case translation even though the parser accepts it. A strategy composition contract is required before claiming D02 coverage.', ['D02'],kind='book-example-fragment')

case('DQ',6,'Can a forecast remain attributed uncertainty rather than an observed fact?',
 'Chapter 6, Michael’s Job Choice; The Decision Tree; What Is Reliable?',
 'Michael assesses startup success at 0.70 and failure at 0.30. These are decision-time judgments. Further branches describe working hours conditional on success and return-to-work possibilities conditional on failure. The program represents only the first split and its attributed uncertainty.',
 '''(dimension outcome "Startup outcome" (nominal success failure))
(decision job
 (subject "Michael job choice")
 (entity michael person "Michael") (entity venture object "startup")
 (define outcomes (possibilities closed (value outcome success) (value outcome failure)))
 (define forecast (distribution (ref outcomes)
  (mass (value outcome success) 7/10) (mass (value outcome failure) 3/10)))
 (alternatives open)
 (context (uncertain (ref michael) (ref venture) (quality outcome) (ref outcomes)))
 (policy unknown (basis "DQ chapter 6 first uncertainty split only")))
(query success-chance (call probability job (label forecast) (value outcome success)))
(query uncertainty (call contexts job))
(query observations (call occurrences job (label measurement)))
(query conditional-tree (call condition job (label forecast)))''',
 [R('Preserve finite possibilities and exact probability masses','represented','distribution, probability query','The probability table is a source-derived analyst definition, not a belief object'),
  R('Preserve holder-scoped uncertainty without asserting outcome','represented','uncertain context; observations is empty','Reliability is not established by a valid distribution'),
  R('Link conditional branches and elicited probabilities to provenance','partially represented','First split only; condition unsupported','No holder-scoped probabilistic tree, expert elicitation, or relevance assessment')],
 'Will querying 0.70 create an observation that the startup succeeded?',
 'No. success-chance reads an exact mass, while observations remains empty. The finite distribution is exhaustive only over its declared first-level support. It does not incorporate the omitted conditional branches.',
 ('(mass (value outcome failure) 3/10)','(mass (value outcome failure) 2/10)'),
 'Construction is rejected: masses total 0.90. Restoring 0.30 repairs mathematical coherence, not expert reliability.',
 'A probability tree with source and information-time annotations is more complete than this flat distribution.',
 'The numerical first split and uncertainty are preserved. Probability ownership, information boundary, and downstream dependence are not fully linked. The rejection protects normalization; it does not verify the forecast. Do not present this as Michael’s complete job decision.', ['D03'],kind='book-example-fragment')

case('DQ',7,'Can cash, preference-equivalent income, time discounting, and risk treatment be distinguished?',
 'Chapter 7, Michael’s Values and Tradeoffs; Making Tradeoffs in Business Decisions',
 'Michael trades extra work time against income. Five additional weekly hours are offset by $15,000 in his stated preferences; ten by $30,000 and fifteen or more by $60,000. The book then uses a five-year horizon and 10% time preference. This specimen isolates the five-hour swap; the $105,000 value is the explicit arithmetic consequence of $120,000 less $15,000, not actual salary.',
 '''(dimension cash "Actual annual pay" (ratio (USD 1 0)))
(dimension equivalent "Michael annual preference equivalent" (affine (USD-equivalent 1 0)))
(bind salary (value cash 120000 USD))
(bind valued-pay (value equivalent 105000 USD-equivalent))
(query retained-value valued-pay)
(query false-cash-equivalence (call compare salary valued-pay))
(query even-swap (call even-swap salary))
(query present-equivalent (call discount valued-pay 1/10 5))''',
 [R('Keep actual pay and preference-equivalent value distinct','represented','Different quality identities; cross-quality comparison rejected','The conversion must be justified outside these accounts'),
  R('Apply an elicited tradeoff with its perspective and range','partially represented','Computed value can be stored in equivalent quality','No elicitation/indifference relation or even-swap contract'),
  R('Separate time and risk transformations','not represented','discount unsupported; no risk-preference transform','A shared dollar label cannot supply either operation')],
 'Can the runtime compare salary and valued-pay just because both concern dollars?',
 'No. The quantities have different meanings. The value 105000 is retained but not derived by the DSL; even-swap and discount have no contract on these receivers.',
 ('(bind valued-pay (value equivalent 105000 USD-equivalent))','(bind valued-pay (value equivalent 90000 USD-equivalent))'),
 'The retained value changes to the ten-extra-hours equivalent. Its derivation remains external. Merely changing this number supplies no machine-readable tradeoff rule.',
 'An attributed indifference table plus separate time and risk functions is the adequate baseline. Keep these functions explicit instead of hiding them inside one scalar score.',
 'The main strength is rejecting false cross-quality substitution. The source’s operation chain is still missing: the authored value is a result, not a represented computation. Neither the risk threshold discussed by the authors nor Michael’s discount rate is made a DSL default.', ['D04'],kind='book-example-fragment',
 baseline_code='salary = 120_000\nequivalent_income = salary - 15_000\nprint({"salary_cash": salary, "annual_preference_equivalent": equivalent_income})\n# This arithmetic is an external reference, not DSL even-swap support.')

case('DQ',8,'Can the runtime reproduce a weighted comparison without claiming a general decision-tree solver?',
 'Chapter 8, Reasoning for Michael’s Job Decision, figure 8.3',
 'The book’s rounded present-equivalent income is $343k for the success branch and $293k for failure. With success probability 0.70, the startup mean is $328k, below staying at $334k. These are already transformed consequence values. We can compile this binary mean to affine interpolation, but the DSL does not consume a probability tree to derive it.',
 '''(dimension equivalent "Present equivalent income" (affine (kUSD 1 0)))
(bind success (value equivalent 343 kUSD))
(bind failure (value equivalent 293 kUSD))
(bind stay (value equivalent 334 kUSD))
(bind startup (call interpolate failure success 7/10))
(query startup-value startup)
(query comparison (call compare startup stay))
(query general-tree-rollback (call rollback startup))''',
 [R('Compute this binary weighted mean on a declared affine scale','represented','interpolate gives 328; compare gives less','The weight is a supplied parameter, not read from a distribution'),
  R('Preserve and evaluate a decision tree with conditional chance/action stages','partially represented','Only one compiled weighted step survives','No tree object, probability linkage, or generic rollback; endpoint derivations omitted')],
 'Does the mean 328 promise that Michael will receive 328?',
 'No. It summarizes two conditional equivalents. Interpolation computes 293 + 0.7 × (343 − 293) = 328; comparison returns less. The rollback query is unsupported. The earlier even swaps and time calculations are outside this fragment.',
 ('(call interpolate failure success 7/10)','(call interpolate failure success 9/10)'),
 'At the counterfactual success probability 0.90, the mean is 338 and comparison becomes greater. This is sensitivity analysis under a changed assumption, not a revised fact from the book.',
 'A weighted sum in a spreadsheet is sufficient for this step. A complete tree representation must additionally retain conditional probabilities, available information, and who controls each action.',
 'The rounded book arithmetic is reproduced using an existing mathematical contract. The DSL has useful compositional computation, so claiming that it cannot compute any expected value would be too strong. What remains missing is the probability-aware meaning and reusable tree evaluation, plus Michael’s upstream transformations and negotiation alternatives.', ['D05'],kind='book-example-fragment',trace_query='startup-value')

case('DQ',9,'Can commitment prescribe action without fabricating that the action occurred?',
 'Chapter 9, Conscious Commitment; Key Points to Remember',
 'Commitment connects an authorized choice to people prepared to act. In this control, a manager grants an employee permission to accept an offer, and the employee has a cue-response commitment. No acceptance event is reported. This is an authored instance of the chapter’s distinction, not a quoted business case.',
 '''(decision implementation
 (subject "offer implementation")
 (entity manager person "manager") (entity worker person "implementer")
 (entity offer object "approved offer")
 (define action (accept (ref worker) (ref offer)))
 (define permission (permission (ref manager) (ref worker) (ref action) granted))
 (define commitment (implementation (ref worker) (ref action) (ref permission) (ref action)))
 (alternatives open (option proceed (ref action)))
 (context (ref permission)) (context (ref commitment))
 (policy unknown (basis "Commitment is supplied, selection reasoning is not")))
(query prescribed (call response implementation (label commitment) (truth #t)))
(query executed (call occurrences implementation (label occurs)))
(query selected (call occurrences implementation (label selected)))''',
 [R('Preserve authorization, commitment, and occurrence as different roles','represented','permission / implementation / response / occurrences','Cue truth is supplied externally; no institutional validation'),
  R('Represent complete implementation responsibility and resources','partially represented','One actor and response are retained','Resources, monitoring, shared ownership, and adjustment rationale absent')],
 'If the cue is true and a response is returned, has implementation happened?',
 'No. prescribed returns the committed action. executed and selected remain empty. The permission is a reported scoped grant, not proof that the manager has institutional authority.',
 ('(truth #t)','(truth ?)'),
 'The cue becomes unknown and the response cannot be triggered as if permission were established. An unknown cue is not a refusal.',
 'A responsibility record and event log suffice for this example. The DSL adds nested role checks and an explicit commitment-response operation.',
 'The distinction between deliberation and action survives. The model deliberately does not add an adoption or occurrence event. The fixed action vocabulary and absent resource model limit a complete business implementation account.', ['D06'])

case('DQ',10,'Can a belief and its supporting reason be inspected without endorsing them?',
 'Chapter 10, Mechanisms of the Mind; Summing Up',
 'The chapter groups biases by mechanisms and introduces external tools and processes as System 3. This control records an analyst believing that an offer is attractive and treating that belief as a reason to accept. It does not infer a cognitive bias from the mere presence of a belief.',
 '''(dimension attractiveness "Offer appraisal" (ordinal poor good))
(decision inquiry
 (subject "offer appraisal")
 (entity analyst person "analyst") (entity offer object "offer")
 (define claim (measurement (ref offer) (quality attractiveness) (value attractiveness good)))
 (alternatives open (option accept-offer (accept (ref analyst) (ref offer))))
 (context (believes (ref analyst) accepts (ref claim)))
 (context (support (believes (ref analyst) accepts (ref claim)) (ref accept-offer)))
 (policy unknown (basis "Reason is reported; no sufficient rule supplied")))
(query reasons (call occurrences inquiry (label support)))
(query belief (call occurrences inquiry (label believes)))
(query facts (call occurrences inquiry (label measurement)))
(query automatic-debiasing (call debias inquiry))''',
 [R('Keep a belief, a reason, and an asserted observation distinct','represented','Scoped believes/support; no outer measurement','A support link is not a sufficient choice rule'),
  R('Represent and evaluate bias mechanisms and external correction','not represented','debias unsupported; no causal cognitive mechanism','No System 1/2/3 processing model or intervention evidence')],
 'Does storing a reason prove that the analyst searched impartially?',
 'No. reasons exposes what was offered as support; facts is empty. The runtime neither verifies the underlying claim nor diagnoses anchoring, confirmation, or another bias.',
 ('(believes (ref analyst) accepts (ref claim)))\n (context (support','(believes (ref analyst) rejects (ref claim)))\n (context (support'),
 'The analyst now rejects the claim in one context while another context still cites acceptance as support. The DSL retains both reports rather than resolving the inconsistency or diagnosing its cause.',
 'An attributed argument graph is an adequate baseline. Diagnosing bias additionally needs the search history, an explicit standard, and evidence for a mechanism.',
 'This fragment preserves epistemic and reason scopes but cannot explain or correct a cognitive process. The variation exposes the lack of cross-context belief revision. No bias label is manufactured to make the case look evaluated.', ['D03','D07'])

case('DQ',11,'Can agreement be preserved without turning it into evidence of decision quality?',
 'Chapter 11, The Agreement Trap and The Advocacy/Approval Myth',
 'The book distinguishes consensus and approval from the six requirements. Two colleagues in this authored control both prefer the same proposal. Their agreement is represented; no strong alternative set, impartial evidence, or complete appraisal is supplied. The other megabiases—narrow framing, illusion of DQ, and comfort zone—remain additional chapter obligations.',
 '''(decision proposal
 (subject "proposal comparison")
 (entity alice person "first colleague") (entity bob person "second colleague")
 (entity offer object "proposal")
 (alternatives closed (option adopt (accept (ref alice) (ref offer)))
   (option decline (reject (ref alice) (ref offer))))
 (context (prefer (ref alice) (ref adopt) (ref decline)))
 (context (prefer (ref bob) (ref adopt) (ref decline)))
 (policy unknown (basis "Consensus is not a supplied quality appraisal or resolver")))
(query agreement (call occurrences proposal (label prefer)))
(query recommendation (call resolve proposal))
(query quality-from-consensus (call decision-quality proposal))''',
 [R('Preserve agreement without inferring a recommendation or quality','represented','Two prefer contexts; unknown policy','No implicit vote aggregation'),
  R('Explain all five process-level megabiases and corrective dialogue','not represented','decision-quality unsupported; no process defect model','Only agreement/approval pressure is probed; other three mechanisms not executed')],
 'Do two matching preferences cause resolve to choose adopt?',
 'No. The preferences are reported attitudes; the policy remains unknown. quality-from-consensus is unsupported. A majority rule would be an additional attributed procedure, not the meaning of consensus.',
 ('(prefer (ref bob) (ref adopt) (ref decline))','(prefer (ref bob) (ref decline) (ref adopt))'),
 'The disagreement becomes visible while resolution stays unknown. Neither agreement nor disagreement alone certifies quality.',
 'An attributed preference list preserves agreement adequately. A process review also needs frame, search, alternative generation, evidence selection, and appraisal history.',
 'The control resists the agreement trap at the representation boundary, but it does not implement a review of megabiases. All five patterns remain named theory obligations; this single pressure cannot stand for full chapter coverage.', ['D07'])

case('DQ',12,'Can analysis, intermediate authorization, and implementation remain distinct?',
 'Chapter 12, Four Phases of Dialogue; Advantages of the DDP, Full Speed Ahead',
 'The oil-sands narrative moves from repeated advocacy for extraction plus an on-site refinery to dialogue, revised alternatives, and authorization of a more modest project using outsourced refining. The fragment retains the two project identities and later adoption. It cannot express their engineering components or the four-phase review process.',
 '''(dimension project "Oil sands project strategy" (nominal onsite-refinery outsourced-refining))
(decision project-review
 (subject "oil sands demonstration")
 (entity leader person "leadership representative")
 (alternatives open
  (option full (answer (value project onsite-refinery)))
  (option modest (answer (value project outsourced-refining))))
 (context (considered (ref leader) (ref full) (time "initial proposal")))
 (context (selected (ref leader) (ref modest) (time "third dialogue meeting")))
 (policy unknown (basis "Book describes analysis and agreement but not a complete cost model")))
(query considered (call occurrences project-review (label considered)))
(query adoption (call occurrences project-review (label selected)))
(query execution (call occurrences project-review (label occurs)))
(query process (call dialogue-process project-review))''',
 [R('Keep consideration, adoption, and execution distinct','represented','considered / selected / occurs inspection','Individual leader stands in for collective leadership; that is a loss'),
  R('Preserve board/team authority, four phases and intermediate agreements','partially represented','Stage labels only; dialogue-process unsupported','No team roles, phase links, budget constraint, or composition of alternatives')],
 'Does the third-meeting selection imply that the refinery was built?',
 'No. Adoption is reported; execution is empty. The strategy label refers to outsourced refining, not building an on-site refinery. The leader entity is an explicit simplification of collective leadership.',
 ('(time "third dialogue meeting")','(time "first dialogue meeting")'),
 'The timestamp label changes, but the interpreter cannot flag the violation of the book’s phase order. A time phrase supplies no inferred chronology.',
 'A staged workflow with board, team, approvals, and decision artifacts is the simplest adequate baseline. A flat selection record cannot replace it.',
 'The strategy and adoption fragment is source-grounded but lossy: collective authority is reduced to a person because selected takes a person, and timing is only labeled. Full representation requires reviewed group authority and workflow semantics. The altered timing is an intentional fidelity counterexample.', ['D02','D06','D07'],kind='book-example-fragment')

case('DQ',13,'Can revised probabilities change a comparison while preserving later choices?',
 'Chapter 13, Robin’s Career Crossroads; figures 13.3–13.5 and subsequent probability revision',
 'Robin compares State U with a consortium. With later job search selected in unfavorable branches, the university score is 68.75. Consortium scores are 100, 80, and 10 with initial probabilities .35/.50/.15, pessimistic .25/.50/.25, then reconsidered .30/.50/.20. The code stores the three calculated means as distinct states; it does not derive their probabilities or the contingent search policy.',
 '''(dimension utility "Robin outcome utility scale" (affine (score 1 0)))
(bind university (value utility 68.75 score))
(bind initial (value utility 76.5 score))
(bind pessimistic (value utility 67.5 score))
(bind reconsidered (value utility 72 score))
(query first-comparison (call compare initial university))
(query feared-comparison (call compare pessimistic university))
(query final-comparison (call compare reconsidered university))
(query belief-revision (call revise initial pessimistic reconsidered))''',
 [R('Keep distinct comparisons across information states','partially represented','Three means and comparisons','Probability ownership, evidence changes, and times are not bound to those values'),
  R('Represent subjective revision and contingent downstream job search','not represented','revise unsupported; tree/policy absent','No claim that reconsideration is Bayesian updating or a job outcome')],
 'Which comparison changes sign, and is that evidence of an observed job experience?',
 'The initial comparison is greater, pessimistic less, and reconsidered greater. These are evaluations of revised beliefs, not three observed outcomes. The runtime compares already calculated means; the external calculation below makes that limitation inspectable.',
 ('(bind pessimistic (value utility 67.5 score))','(bind pessimistic (value utility ? score))'),
 'feared-comparison becomes unknown rather than being treated as zero or replaced with the final comparison.',
 'A versioned decision tree with probability assessments, utility rationale, and later actions is more complete. Three scalar means hide all of those relationships.',
 'The source’s numerical reversal is reproducible, but this fragment compresses away the very revision and contingent-choice structure the chapter teaches. The external weighted sums are arithmetic references only. A correct final preference does not make this a complete Robin program.', ['D03','D05','D07','T08'],kind='book-example-fragment',
 baseline_code='scores = (100, 80, 10)\nfor label, probabilities in [("initial", (.35,.50,.15)), ("pessimistic", (.25,.50,.25)), ("reconsidered", (.30,.50,.20))]:\n    print(label, sum(p*v for p,v in zip(probabilities, scores)))\nprint("State U", .75*85 + .25*20)\n# External reference; the DSL above only receives the resulting scores.')

case('DQ',14,'Can an information-gathering strategy be distinguished from immediate full deployment?',
 'Chapter 14, Competing Reports; The Bottom Line, figure 14.6',
 'Amoco’s analysis adds a market test. The simplified tree has a 20% path leading to continued marketing with conditional expected value $360m and an 80% discontinuation path costing $10–20m. Using the midpoint loss $15m gives $60m projected value. The board authorizes the test; this is not a reported realized $60m profit. The detailed model behind $360m is not fully supplied.',
 '''(dimension project-value "Projected market test value" (affine (million-USD 1 0)))
(dimension strategy "Amoco course" (nominal status-quo full-switch market-test))
(bind continue-value (value project-value 360 million-USD))
(bind stop-value (value project-value -15 million-USD))
(bind test-mean (call interpolate stop-value continue-value 1/5))
(decision amoco
 (subject "unleaded gasoline strategy")
 (alternatives open
  (option stay (answer (value strategy status-quo)))
  (option switch (answer (value strategy full-switch)))
  (option test (answer (value strategy market-test))))
 (policy unknown (basis "Board authorization reported in source; collective adoption not encoded here")))
(query projected-value test-mean)
(query distinct-options (call alternatives amoco))
(query observed-payoff (call occurrences amoco (label measurement)))
(query value-of-information (call value-of-information amoco))''',
 [R('Distinguish test alternative from immediate deployment','partially represented','Three strategy identities and projected value','Contingent continuation, test observations, and collective authorization are omitted'),
  R('Reproduce the reported simplified projected arithmetic','represented','Affine interpolation yields 60','Uses a stated midpoint approximation; not a realized benefit'),
  R('Compute general information value under downstream choices','not represented','value-of-information unsupported','Missing detailed conditional model is also a source limitation')],
 'Is projected-value an observation of Amoco’s eventual profit?',
 'No. It is 0.2×360 + 0.8×(−15) = 60 under the simplified assumptions. observed-payoff is empty. The test alternative’s name does not encode the learn-then-act policy.',
 ('(value project-value -15 million-USD)','(value project-value -20 million-USD)'),
 'Using the source’s upper cost endpoint makes the projection 56. This changes a modeling assumption within the stated range, not a realized outcome.',
 'A decision tree distinguishing test results, subsequent action choices, and payoffs is adequate. A scalar projection is useful but cannot explain test value by itself.',
 'The projection and option distinction survive. Expert disagreement, the president’s adopted probability judgment, and the board’s collective authorization do not. Preserve these omissions rather than claiming the 60 result reproduces the full strategic decision or a causal return on decision analysis.', ['D02','D03','D05','D08','T04'],kind='book-example-fragment',trace_query='projected-value')

case('DQ',15,'Can a decision record establish an organization’s decision capability?',
 'Chapter 15, The Components of ODQ; Reaching ODQ',
 'Organizational DQ combines an agenda, competencies, roles, tools, processes, and culture. The control records a manager asking an analyst to prepare a choice and granting scoped permission. That is evidence of a described interaction, not proof that the organization consistently makes good decisions.',
 '''(decision organization
 (subject "project approval")
 (entity manager person "manager") (entity analyst person "analyst")
 (define prepare (choose (ref analyst) (ref organization)))
 (alternatives open)
 (context (requests (ref manager) (ref analyst) (ref prepare)))
 (context (permission (ref manager) (ref analyst) (ref prepare) granted))
 (policy unknown (basis "Organizational control; no project alternatives or decision rule")))
(query roles (call contexts organization))
(query capability (call organizational-quality organization))''',
 [R('Retain distinct requester, actor, and scoped authorization','represented','requests and permission roles','No inference of legitimate institutional authority'),
  R('Represent organization-wide competence, agenda, and adoption','not represented','organizational-quality unsupported','No recurrent agenda, skill development, maturity, or outcome-evaluation model')],
 'Does a granted permission demonstrate organizational DQ?',
 'No. roles shows two reported relationships only. Organizational quality has no supplied contract. Permission is also not evidence that the analyst performed the action.',
 ('(ref prepare) granted)','(ref prepare) refused)'),
 'The permission becomes refused while the request remains. A request does not override a refusal or silently grant authority.',
 'A role-and-permission record handles this interaction. Organizational capability needs a broader process and competency model with evidence across decisions.',
 'The source’s role distinction is expressible, but a single interaction cannot represent organizational adoption or certify capability. The example deliberately leaves the project open and its process unknown. Organization-level quantities need separate semantic accounts.', ['D06','D07'])

case('DQ',16,'Can a practice commitment be represented without claiming that skill improved?',
 'Chapter 16, What Next?',
 'The authors recommend practicing on manageable significant decisions, then developing skills for more complex ones. This control commits a learner to reviewing an offer when a weekly cue occurs. A prescribed action is represented; a training history or measured competence gain is not.',
 '''(decision practice
 (subject "weekly decision practice")
 (entity learner person "learner") (entity offer object "practice offer")
 (define exercise (accept (ref learner) (ref offer)))
 (define practice-plan (implementation (ref learner) (ref exercise) ? (ref exercise)))
 (alternatives open)
 (context (intends (ref learner) (ref exercise) (time "next practice")))
 (context (ref practice-plan))
 (policy unknown (basis "Illustrative practice commitment, not a learning model")))
(query next-practice (call response practice (label practice-plan) (truth #t)))
(query completed (call occurrences practice (label occurs)))
(query learned (call learn practice))''',
 [R('Separate a practice intention and triggered response from execution','represented','intends / implementation / response; no occurrences','The specific acceptance exercise is an authored simplification'),
  R('Track learning, transfer, and improvement through repeated decisions','not represented','learn unsupported','No competency state, feedback update, or longitudinal evaluation')],
 'If the next action is returned, has the learner improved?',
 'No. The cue selects a response from an already stated commitment. No exercise occurrence or skill measurement has been supplied, and learn has no contract.',
 ('(truth #t)','(truth #f)'),
 'A false cue does not prescribe the response. The intention remains described; there is no automatic cancellation or learning event.',
 'A practice plan plus a separate evaluation log is sufficient. Skill improvement requires independent outcomes and a defined assessment procedure.',
 'The program covers intention and cue-response structure, not the chapter’s learning trajectory or transfer of competence. Correct execution is useful feedback on this contract but cannot demonstrate human learning. Retain the distinction when adding later practice notebooks.', ['D06','D07','T08'])
