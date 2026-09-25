"""Thinking and Deciding fourth-edition challenges; judgments are authored reviews."""
from coverage_cases_common import case, R

case('TD',1,'Can searching for a course preserve newly discovered evidence and an unfinished choice?',
 'Fourth edition, pp. 7–8, elective-course example; p. 29 conclusion',
 'A student hears about Soviet-American relations, learns of extensive reading and a twenty-page paper, and looks for another modern-history course. The workload of American history since World War II still needs checking. The book gives no final selection. This fragment preserves two considered options and the known-versus-unknown workload distinction.',
 '''(dimension workload "Course workload" (ordinal light heavy))
(decision elective
 (subject "elective course")
 (entity student person "student")
 (entity soviet object "Soviet American relations course")
 (entity american object "postwar American history course")
 (alternatives open (option first (accept (ref student) (ref soviet)))
   (option second (accept (ref student) (ref american))))
 (context (considered (ref student) (ref first) (time "friend recommendation")))
 (context (measurement (ref soviet) (quality workload) (value workload heavy)))
 (context (measurement (ref american) (quality workload) (value workload ?)))
 (policy unknown (basis "Baron gives an ongoing search, not a final answer")))
(query evidence (call occurrences elective (label measurement)))
(query choice (call resolve elective))
(query search (call search elective))''',
 [R('Keep alternatives, evidence, missingness, and unfinished choice','represented','Open alternatives, measurements, unknown policy','Heavy is an authored ordinal compression of the described workload'),
  R('Represent the search that discovers possibilities, evidence and goals','partially represented','considered and open scope retain fragments','No search state, discovered-goal links, or inquiry operation')],
 'Should the unknown workload of the second course become light because the student hopes it will be easier?',
 'No. evidence retains ?. resolve is unresolved; search is unsupported. The original text distinguishes the student’s tentative hope from evidence that still needs to be obtained.',
 ('(value workload ?)','(value workload light)'),
 'Now the second workload is stated as light, but the choice remains unresolved. This is a counterfactual new observation; it is not justified by the original passage.',
 'A search log connecting options, questions, evidence, and goals is the adequate baseline. A static option list cannot record the discovery process.',
 'The unfinished choice and workload uncertainty survive. The source of the suggestion, modern-history and interest goals, actual rejection of the first course, and subsequent information search are not fully encoded. This is a fragment of search, not a complete elective program.', ['T01','D02','D03'],kind='book-example-fragment')

case('TD',2,'Can equal probabilities coexist with a reported judgment that favors a more typical sequence?',
 'Fourth edition, pp. 31–32, exact birth-order sequences; pp. 58–59 conclusion',
 'The two exact six-birth sequences are GBGBBG and BGBBBB. With independent equally likely births, each has probability 1/64. If 72 families had the first sequence, the chapter’s best estimate for the second is also 72. The “other” state below aggregates the remaining 62 sequences; that aggregation is our explicit arithmetic, not an additional source category.',
 '''(dimension sequence "Exact birth sequence or remainder" (nominal GBGBBG BGBBBB other))
(decision judgment
 (subject "birth sequence likelihood")
 (define outcomes (possibilities closed (value sequence GBGBBG) (value sequence BGBBBB) (value sequence other)))
 (define normative (distribution (ref outcomes)
  (mass (value sequence GBGBBG) 1/64) (mass (value sequence BGBBBB) 1/64)
  (mass (value sequence other) 62/64)))
 (alternatives open)
 (policy unknown (basis "Normative illustration; no individual observed answer supplied")))
(query balanced-sequence (call probability judgment (label normative) (value sequence GBGBBG)))
(query unbalanced-sequence (call probability judgment (label normative) (value sequence BGBBBB)))
(query predicted-human-answer (call resolve judgment))''',
 [R('Preserve the two exact events and coherent equal masses','represented','Distinct nominal events, exact distribution','Independence and multiplication are not represented or derived'),
  R('Distinguish normative, descriptive, and prescriptive models','partially represented','No human answer inferred from normative masses','No explicit model-role objects or theory-comparison operation')],
 'Is BGBBBB less likely because it contains only one girl?',
 'Both queries return 0.015625. A single exact sequence is not the whole class of sequences with one girl. The program stores the derived masses, so it has not reasoned from six independent births.',
 ('(mass (value sequence BGBBBB) 1/64)','(mass (value sequence BGBBBB) 2/64)'),
 'The model rejects the unnormalized distribution. A coherent alternative judgment would also need a compensating change elsewhere and a stated interpretation.',
 'A probability table plus an explicit independent-birth generative model would retain more meaning. The table alone supports lookup, not a derivation or behavioral prediction.',
 'The two source events and mathematical result survive. The individual bias mechanism and any prescription are absent. The equality demonstrates one normative calculation only; it does not establish that people use or understand that calculation.', ['T02','T03'],kind='book-example-fragment',
 baseline_code='p_sequence = (1/2)**6\nprint({"each_exact_sequence": p_sequence, "second_count_estimate": 72})\n# External derivation under the book’s independence/equal-likelihood assumptions.')

case('TD',3,'Can the cost of further thinking matter to a stopping rule?',
 'Fourth edition, pp. 61–62 and 74–75, rationality and goal achievement',
 'Baron evaluates thinking by its contribution to goals, including its costs. In this authored control, one more inquiry has an estimated benefit of 3 utility units and a cost of 2 on the same stipulated scale. The values are assumptions, not measured cognitive effort from the book.',
 '''(dimension utility "Net contribution to the stated goal" (affine (util 1 0)))
(dimension activity "Deliberation action" (nominal search stop))
(bind benefit (value utility 3 util)) (bind cost (value utility 2 util))
(decision effort
 (subject "further inquiry")
 (alternatives closed (option continue (answer (value activity search)))
   (option finish (answer (value activity stop))))
 (policy (basis hypothesis "Marginal benefit exceeds cost control")
  (rule useful (test (call compare benefit cost) greater) (choose continue))
  (otherwise finish)))
(query next-step (call resolve effort))
(query net-benefit (call difference benefit cost))
(query discover-goals (call goals effort))''',
 [R('Use goal-relative benefit and effort in a stopping decision','represented','Same-scale comparison and first-match policy','Scale commensurability and estimates are stipulated'),
  R('Discover neglected goals and assess rationality under competing standards','not represented','goals unsupported; only supplied utility values','No general rationality assessment or search for goals')],
 'Does rational thinking require continuing this search whatever it costs?',
 'No. Here benefit exceeds cost by one unit, so continue is selected. The result is conditional on a stipulated common scale, not a claim that all thought is worth quantifying this way.',
 ('(bind cost (value utility 2 util))','(bind cost (value utility 4 util))'),
 'Net benefit becomes −1 and the rule chooses finish. Stopping under these premises differs from asserting that every possibility has been examined.',
 'A two-number comparison is sufficient for this control; a useful real account additionally needs elicited goals and evidence for marginal search benefits.',
 'The cost-sensitive rule is representable, but it is an authored prescriptive control. It does not label actual participants irrational or implement Baron’s broader rationality argument. Changing omitted goals may reverse the judgment without changing arithmetic.', ['T01','T02'],trace_query='next-step')

case('TD',4,'Can a counterexample to “vowel implies even” be separated from its converse?',
 'Fourth edition, pp. 88–89, four-card selection; p. 97 conclusion',
 'Cards show A, K, 4, and 7. A can hide an odd number and 7 can hide a vowel, which would violate the rule. K and 4 cannot create such a violation. The program constructs one hypothetical completion for each card and evaluates “vowel and not even.” It does not search all hidden faces by itself.',
 '''(decision cards
 (subject "four card rule test")
 (define A-violation (and #t (not #f)))
 (define K-violation (and #f (not #f)))
 (define four-violation (and #t (not #t)))
 (define seven-violation (and #t (not #f)))
 (alternatives open)
 (policy unknown (basis "Constructed hidden-face witnesses for the book rule")))
(query A (call evaluate cards (label A-violation)))
(query K (call evaluate cards (label K-violation)))
(query four (call evaluate cards (label four-violation)))
(query seven (call evaluate cards (label seven-violation)))
(query discover-tests (call counterexamples cards))''',
 [R('Evaluate a directional conditional’s concrete violation','represented','and / not Boolean witnesses','Truth values are supplied; the reader reconstructs the card roles'),
  R('Represent cards, hidden-face possibilities, and select all necessary tests','partially represented','Witness definitions preserve only a truth-table fragment','No quantified rule, variable binding, or counterexample search')],
 'Which of these four supplied completions violates the rule?',
 'A and seven return true; K and four return false. This is not proof that turning 4 is useful: a vowel behind an even number is compatible with the rule. Discovering the witness is outside this evaluator.',
 ('(define A-violation (and #t (not #f)))','(define A-violation (and #t (not #t)))'),
 'A’s new hypothetical completion is even, so it is no longer a violation. A still needs turning in the original task because another possible completion could violate the rule.',
 'A table of visible face, possible hidden faces, and whether each completion violates the rule is more adequate than four unbound Boolean expressions.',
 'The logical test is executable but the source’s epistemic search task is compressed away. A matching A/7 output is insufficient to claim a complete four-card representation. Preserve possible completions and quantify the search before making that claim.', ['T02','T04'],kind='book-example-fragment')

case('TD',5,'Can a stored joint distribution produce a posterior without an external conditioning calculation?',
 'Fourth edition, pp. 121–123, mammography teaching example; pp. 134–135 conclusion',
 'The historical example assumes prevalence .10, sensitivity .90, and false-positive rate .20. Per 100 hypothetical cases: 9 have disease and a positive result, 1 disease and negative, 18 no disease and positive, 72 no disease and negative. These are the book’s teaching assumptions, not current clinical data. The posterior is 9/(9+18)=1/3.',
 '''(dimension joint "Disease and test result" (nominal disease-positive disease-negative healthy-positive healthy-negative))
(decision evidence
 (subject "positive test probability")
 (define support (possibilities closed
  (value joint disease-positive) (value joint disease-negative)
  (value joint healthy-positive) (value joint healthy-negative)))
 (define frequencies (distribution (ref support)
  (mass (value joint disease-positive) 9/100) (mass (value joint disease-negative) 1/100)
  (mass (value joint healthy-positive) 18/100) (mass (value joint healthy-negative) 72/100)))
 (alternatives open) (policy unknown (basis "Historical probability exercise, not medical advice")))
(query true-positive-joint (call probability evidence (label frequencies) (value joint disease-positive)))
(query false-positive-joint (call probability evidence (label frequencies) (value joint healthy-positive)))
(query posterior (call condition evidence (label frequencies)))''',
 [R('Store coherent joint event masses','represented','Four support states and exact distribution','State components are encoded in labels, not structured event conjunctions'),
  R('Condition on evidence and preserve conditioning direction','partially represented','Inputs survive; condition unsupported','No event algebra, conditionalization, or calibration collection')],
 'Is true-positive-joint equal to the chance of disease given a positive test?',
 'No. It is 0.09 for the joint event. The two positive-event masses sum to 0.27, yielding 1/3 after conditioning. That last step is not performed by the DSL query.',
 ('(mass (value joint disease-positive) 9/100)','(mass (value joint disease-positive) 90/100)'),
 'Replacing the joint mass by sensitivity breaks normalization. The rejected program catches this particular confusion, but cannot by itself teach or infer the correct conditioning direction.',
 'A joint table with component events and a conditioning function is the adequate baseline. Naming states with hyphens does not supply compositional event semantics.',
 'The supplied masses and distinction between joint and posterior probability remain inspectable. The event products and Bayes operation are not represented. External arithmetic completes this exercise only as a reference, not as DSL capability or a clinical recommendation.', ['T03'],kind='book-example-fragment',
 baseline_code='from fractions import Fraction\njoint_disease_positive = Fraction(9,100)\njoint_healthy_positive = Fraction(18,100)\nposterior = joint_disease_positive / (joint_disease_positive + joint_healthy_positive)\nprint("P(disease | positive) =", posterior, float(posterior))')

case('TD',6,'Can a judgment be compared with a normative value without diagnosing its psychological cause?',
 'Fourth edition, pp. 137–138 and 159–160, probability judgment and explanations of bias',
 'The chapter distinguishes observed errors from the mechanisms that might produce them. This authored control has a person judge an event at .80 when an analyst’s stipulated reference is .50. Two different quality identities keep the report and reference separate until an explicit shared calibration is supplied.',
 '''(dimension reported "Reported event probability on a stipulated scale" (measured 0 1 probability))
(dimension reference "Analyst probability reference" (measured 0 1 probability))
(bind judgment (value reported 0.8 probability))
(bind standard (value reference 0.5 probability))
(query report judgment)
(query unsupported-alignment (call gap judgment standard))
(query cognitive-cause (call bias judgment))''',
 [R('Preserve a report separately from an evaluator’s reference','represented','Distinct quality identities','This distinction is authored; it requires explicit alignment for comparison'),
  R('Evaluate error and explain a heuristic or mechanism','partially represented','Values retained; no cross-quality calibration or bias contract','An error alone cannot identify availability, anchoring, or confirmation bias')],
 'Does the numerical difference .30 prove a particular bias?',
 'No. The current DSL first rejects the cross-quality gap. Even a justified common scale would only establish disagreement with the chosen standard, not its psychological cause.',
 ('(value reference 0.5 probability)','(value reported 0.5 probability)'),
 'Under the explicit counterfactual assumption that both use the reported scale, gap becomes .30. Cognitive diagnosis remains unsupported. This change asserts comparability; it does not establish it empirically.',
 'An observation record with elicitation method, event, and an explicitly aligned reference supports error analysis. Causal attribution needs more evidence.',
 'The guard against accidental scale mixing is useful, but probability judgments need structured events, ownership, and elicitation conditions beyond dimension names. A numeric mismatch must not be promoted to an explanation of the person’s reasoning.', ['T02','T03'])

case('TD',7,'Can information change a probability while leaving the treatment decision unchanged?',
 'Fourth edition, pp. 178–180, fictional umphitis/Z-ray example',
 'In the original umphitis example, the disease probability is .8, a positive test confirms disease, and a negative result lowers it to .6. Giving unnecessary treatment and withholding needed treatment are equally bad, so all three probabilities favor treatment. We encode that threshold rule as an explicitly derived teaching policy; no real medical claim is involved.',
 '''(dimension chance "Probability of fictional umphitis" (measured 0 1 probability))
(dimension treatment "Treatment action" (nominal treat withhold))
(bind belief (value chance 0.6 probability))
(decision patient
 (subject "fictional treatment decision")
 (alternatives closed (option give (answer (value treatment treat)))
   (option skip (answer (value treatment withhold))))
 (policy (basis hypothesis "Threshold derived from the book's equal-error-cost assumption")
  (rule more-likely (test (call compare belief (value chance 0.5 probability)) greater) (choose give))
  (otherwise skip)))
(query after-negative-test (call resolve patient))
(query information-value (call value-of-information patient))''',
 [R('Reproduce unchanged action after an informative negative test','represented','0.6 > 0.5 selects treat','The threshold is derived under equal error costs; exact tie is an authored fallback'),
  R('Evaluate a test over all possible results and its cost','partially represented','Single post-test decision executable; information-value unsupported','Test likelihoods, all contingent branches and cost not encoded')],
 'Does learning a lower disease probability necessarily change treatment?',
 'No. The probability falls but remains above the decision boundary, so the selected action remains treat. This explains why information gain and decision benefit differ.',
 ('(bind belief (value chance 0.6 probability))','(bind belief (value chance 0.8 probability))'),
 'The pre-test .8 yields the same action. Try 1.0 for the positive result and then an authored .4 counterfactual: only .4 changes this rule’s action. The .4 is not the original source case.',
 'A contingent decision table with test-result probabilities, action losses, and test cost is sufficient to calculate information value.',
 'The source’s key action-invariance result is reproduced at the three stated probabilities. It does not show a generic value-of-information calculation or represent the complete test. Probability here is an explicitly bounded dimension, not a compositional probability model.', ['T04','T05'],kind='book-example-fragment',trace_query='after-negative-test')

case('TD',8,'Can paired measurements support association without becoming a causal claim?',
 'Fourth edition, pp. 183–184, table 8.1; p. 198 conclusion',
 'The book lists five children’s heights in inches and weights in pounds: A 48/45, B 43/35, C 51/55, D 46/44, E 45/40. Their correlation is approximately .98. The DSL stores paired interpreted records but supplies no dataset correlation operation. Prediction from these observations does not establish what changing height would cause.',
 '''(dimension height "Observed height" (ratio (inch 1 0)))
(dimension weight "Observed body weight" (ratio (lb 1 0)))
(bind A (record (source "Baron table 8.1 child A") (height (value height 48 inch)) (weight (value weight 45 lb))))
(bind B (record (source "Baron table 8.1 child B") (height (value height 43 inch)) (weight (value weight 35 lb))))
(bind C (record (source "Baron table 8.1 child C") (height (value height 51 inch)) (weight (value weight 55 lb))))
(bind D (record (source "Baron table 8.1 child D") (height (value height 46 inch)) (weight (value weight 44 lb))))
(bind E (record (source "Baron table 8.1 child E") (height (value height 45 inch)) (weight (value weight 40 lb))))
(query child-A A)
(query comparison (call compare (call view A (label height)) (call view B (label height))))
(query association (call correlation A B C D E))''',
 [R('Preserve paired measurements, units and attribution','represented','Five records; view and compare retain qualities','No sampling protocol or population inference asserted'),
  R('Estimate association without asserting intervention effects','partially represented','Observations retained; correlation unsupported','No dataset, fitted predictive model, or causal model')],
 'Can the DSL calculate .98 merely because it stores all ten numbers?',
 'No. It can compare same-quality measurements and preserve pairings, but correlation is unsupported on record A. The external calculation below reproduces association, not a causal effect.',
 ('(value weight 45 lb)','(value weight 70 lb)'),
 'Child A’s weight changes in the displayed record while height comparison stays the same. The external reference still uses the printed source table and must not be mistaken for recomputation from this edited DSL.',
 'A typed data table and an explicit Pearson-correlation function are sufficient. A causal inference requires additional assumptions or evidence.',
 'All five source pairs survive, unlike a name-only dataset. Numeric regression and correlation do not belong to the record account. The baseline is deliberately labeled as an independent source calculation; it cannot silently supply a missing DSL operation.', ['T04','C10'],kind='book-example-fragment',
 baseline_code='from statistics import correlation\nsource_height = [48,43,51,46,45]\nsource_weight = [45,35,55,44,40]\nprint("Source-table Pearson r:", correlation(source_height, source_weight))\n# Independent source reference; not recomputed from edited DSL records.')

case('TD',9,'Can contrary evidence and an unchanged belief both remain visible?',
 'Fourth edition, pp. 199–200 and 226–227, actively open-minded thinking',
 'The chapter recommends actively seeking alternatives and counterevidence. This control gives an analyst a favorable belief about an offer plus an opposing reason. The existence of a recorded objection does not establish that the analyst weighed it or revised the belief.',
 '''(dimension quality "Assessed offer quality" (ordinal poor good))
(decision inquiry
 (subject "offer evidence review")
 (entity analyst person "analyst") (entity offer object "offer")
 (define positive (measurement (ref offer) (quality quality) (value quality good)))
 (define negative (measurement (ref offer) (quality quality) (value quality poor)))
 (alternatives open (option adopt (accept (ref analyst) (ref offer))))
 (context (believes (ref analyst) accepts (ref positive)))
 (context (oppose (ref negative) (ref adopt)))
 (policy unknown (basis "No account of how contrary evidence changes belief")))
(query belief (call occurrences inquiry (label believes)))
(query counterevidence (call occurrences inquiry (label oppose)))
(query updated-belief (call revise inquiry))''',
 [R('Preserve beliefs and reasons for or against options','represented','believes and oppose retain different scopes','A reported reason is not independently established evidence'),
  R('Model impartial search, evaluation, and belief revision','not represented','revise unsupported','No search history, neutral-evidence/order checks, or update rule')],
 'Does the presence of counterevidence prove that thinking was open-minded?',
 'No. Both belief and objection are retained, but there is no represented act of weighing them. revised-belief is not manufactured from the objection.',
 ('(context (oppose (ref negative) (ref adopt)))','(context (support (ref negative) (ref adopt)))'),
 'The objection query becomes empty. The grammar accepts the negative appraisal being used as support; it cannot infer the missing warrant or judge that this reason is sensible.',
 'An argument-and-revision log with explicit warrants is adequate. Mere storage of pro and con statements is weaker.',
 'The distinction between contrary information and its use is visible. The source’s search and impartiality prescriptions are not implemented. The accepted counterfactual exposes a semantic review obligation beyond type checking: reason direction needs source justification.', ['T01','T04'])

case('TD',10,'Can equal expected money differ from expected utility?',
 'Fourth edition, pp. 233–234 and 255–256, expected utility and nonlinear valuation',
 'This authored control compares a certain $25 with a 50/50 lottery paying $0 or $100. Expected money favors the lottery ($50), but under the stipulated utility square root of dollars, both have utility 5. The book motivates nonlinear utility; these particular payoffs are a control, not an extracted experiment.',
 '''(dimension utility "Stipulated square-root money utility" (affine (util 1 0)))
(bind zero (value utility 0 util)) (bind high (value utility 10 util))
(bind sure (value utility 5 util))
(bind lottery (call interpolate zero high 1/2))
(query lottery-utility lottery)
(query comparison (call compare lottery sure))
(query utility-elicitation (call elicit sure))''',
 [R('Compute a binary expected utility with a declared common scale','represented','interpolate and compare return 5 and equal','Utility mapping and probability are supplied independently'),
  R('Bind probabilities, utilities, goals, and a generic optimal-choice rule','partially represented','Only compiled arithmetic retained','No elicitation, distribution-aware expectation, or general maximizer')],
 'Must the larger expected monetary amount have larger expected utility?',
 'No. The endpoints already encode a nonlinear utility interpretation. Interpolation averages utilities, so the result equals the certain outcome’s utility; it does not average dollars and then apply utility.',
 ('(call interpolate zero high 1/2)','(call interpolate zero high 3/4)'),
 'The lottery utility becomes 7.5 and comparison becomes greater. Explain which assumption changed and why the certain utility did not.',
 'A payoff distribution, explicit utility function, and expectation suffice. A table of transformed values can reproduce one calculation but hides the function and its elicitation.',
 'The calculation is genuine DSL execution, not a hidden Python optimizer. The source’s goal-based normative interpretation is represented only through an authored quality description and transformed inputs. General utility and expected-choice semantics remain incomplete.', ['T05','D04'],trace_query='lottery-utility')

case('TD',11,'Can the certainty-effect preference pattern be retained without repairing it?',
 'Fourth edition, p. 263, certainty effect and the pi function',
 'The chapter describes preferring certain $30 to an 80% chance of $45, yet preferring a 20% chance of $45 to a 25% chance of $30. Remaining outcomes pay zero. These preferences cannot both follow the same simple expected-utility ordering under common scaling. The specimen preserves the pattern as reported; it does not replace it with an expected-money recommendation.',
 '''(dimension lottery "Lottery identity" (nominal sure30 win45-p80 win30-p25 win45-p20))
(decision original
 (subject "certain versus uncertain prize")
 (entity person person "illustrative chooser")
 (alternatives closed (option certain (answer (value lottery sure30)))
  (option risky (answer (value lottery win45-p80))))
 (context (prefer (ref person) (ref certain) (ref risky)))
 (policy unknown (basis "Reported preference pattern, not an inferred process")))
(decision scaled
 (subject "scaled prize probabilities")
 (entity person person "illustrative chooser")
 (alternatives closed (option smaller (answer (value lottery win30-p25)))
  (option larger (answer (value lottery win45-p20))))
 (context (prefer (ref person) (ref larger) (ref smaller)))
 (policy unknown (basis "Same described preference pattern")))
(query first-preference (call contexts original))
(query second-preference (call contexts scaled))
(query choice-weighting (call prospect-value scaled))''',
 [R('Retain two choice sets and their reported preference directions','represented','Separate decisions and prefer contexts','Cross-decision person identity is carried only by the source account'),
  R('Preserve lotteries, reference values and probability weighting','partially represented','Lottery identities only; prospect-value unsupported','Amounts/probabilities embedded in labels; no pi function or expected-utility consistency operation')],
 'Would choosing the higher expected-money lottery preserve the source’s first preference?',
 'No. first-preference retains the stated preference for certainty. The options are only identifiers in this fragment: their suggestive names do not give the runtime lottery structure.',
 ('(prefer (ref person) (ref larger) (ref smaller))','(prefer (ref person) (ref smaller) (ref larger))'),
 'The scaled preference reverses. The grammar accepts either pattern and does not diagnose expected-utility inconsistency; that requires a separate comparison model.',
 'A structured pair of lottery choice tasks, linked participant, and attributed valuation model is more adequate than four names.',
 'The visible preference pattern survives, but the payoffs and probabilities do not survive as structured operands. This is intentionally a rejected full-case translation. A model label or valuation weight alone would not implement prospect theory.', ['T05','T06'],kind='book-example-fragment')

case('TD',12,'Can a noncompensatory threshold be represented without turning it into a weighted sum?',
 'Fourth edition, pp. 289–290 and 308–309, certain choice and heuristics',
 'Some choice strategies reject an option failing a threshold, regardless of strengths elsewhere. This authored control rejects a computer above a $1,000 budget. No compensating speed benefit is allowed by this particular policy. It illustrates a strategy discussed in the chapter, not a claim that the strategy is always best.',
 '''(dimension price "Computer price" (ratio (USD 1 0)))
(dimension choice "Purchase response" (nominal buy decline))
(bind offer (value price 1200 USD))
(decision purchase
 (subject "computer budget threshold")
 (alternatives closed (option buy (answer (value choice buy)))
  (option decline (answer (value choice decline))))
 (policy (basis hypothesis "Authored strict budget heuristic")
  (rule too-costly (test (call compare offer (value price 1000 USD)) greater) (choose decline))
  (otherwise buy)))
(query answer (call resolve purchase))
(query context-effect (call framing-effect purchase))''',
 [R('Represent an explicit noncompensatory threshold strategy','represented','Ordered guard and final otherwise','Equality buys; that tie behavior is explicitly authored'),
  R('Model presentation, reference points and choice-set effects','not represented','framing-effect unsupported','No attention model, mental accounts, or dynamic option-set response')],
 'Could more speed override this policy’s price rejection?',
 'No. The declared rule only inspects price and selects decline at 1200. That is faithful to this noncompensatory control, not evidence that price should always dominate.',
 ('(bind offer (value price 1200 USD))','(bind offer (value price 1000 USD))'),
 'At equality, too-costly is false and buy is selected. Changing the intended threshold from strict to inclusive would require a different explicit policy.',
 'A simple threshold rule is adequate here. Explaining context-sensitive preference reversals requires option-set and presentation semantics beyond this rule.',
 'The fixed strategy is expressible and inspectable. It covers one mechanism while leaving prominence, mental accounting, sunk costs and framing effects unmodeled. A resolved answer is not a proof of utility maximization.', ['T06'],trace_query='answer')

case('TD',13,'Can two ratings of 80 remain incomparable when their anchors differ?',
 'Fourth edition, pp. 311–312 and 339–340, elicitation and inconsistent utility methods',
 'Utility measurement depends on the elicitation question, anchors, and respondent. In this control, a health rating uses worst/best health anchors and a financial rating uses a different outcome range. Both are encoded as 80; the numeric agreement does not make them the same quantity.',
 '''(dimension health-rating "Health rating with fixed health anchors" (measured 0 100 score))
(dimension financial-rating "Financial rating with distinct anchors" (measured 0 100 score))
(bind health (value health-rating 80 score))
(bind finance (value financial-rating 80 score))
(query observed-rating health)
(query false-comparability (call compare health finance))
(query elicit-utility (call standard-gamble health))''',
 [R('Prevent automatic comparison of distinct elicited scales','represented','Separate quality identities','Anchor details still reside in descriptions rather than structured outcomes'),
  R('Represent elicitation questions, responses, anchors and inferred utility','partially represented','Can retain values but no standard-gamble operation','No structured instrument, calibration, or consistency analysis')],
 'Should two 80s compare equal merely because both use a score unit?',
 'No. false-comparability is invalid because the interpretation identities differ. The representation protects a boundary but does not supply a method for aligning the scales.',
 ('(bind finance (value financial-rating 80 score))','(bind finance (value health-rating 80 score))'),
 'The comparison becomes equal only after explicitly asserting the same interpretation. This would be a source distortion if the anchors actually remained different.',
 'An elicitation record with respondent, question, anchored outcomes and response is the adequate baseline. A quantity and method name alone lose the measurement conditions.',
 'Scale identity is handled usefully, but complete utility measurement is not. The accepted counterfactual demonstrates why successful execution after changing a type is not evidence that the semantic conversion is justified.', ['T06'])

case('TD',14,'Can a computer’s raw attributes be distinguished from their utilities and tradeoff weights?',
 'Fourth edition, pp. 349–351, computer MAUT example and table 14.1',
 'The table’s computer A has 64 KB memory, 100 MB disk and $500 price; B has 640 KB, 200 MB and $1,500. Their per-attribute utilities are A=(0,0,100), B=(100,50,50). C=(0,100,0), D=(100,50,0). Equal 0–100 endpoints do not align tradeoffs. The text uses a disk range worth half the price range and warns that memory–disk dependence can invalidate additivity.',
 '''(dimension memory "Installed memory" (ratio (KB 1 0)))
(dimension price "Purchase price" (ratio (USD 1 0)))
(dimension memory-utility "Utility over the stated memory range" (measured 0 100 score))
(dimension price-utility "Utility over the stated price range" (measured 0 100 score))
(bind A-memory (value memory 64 KB)) (bind B-memory (value memory 640 KB))
(bind A-price (value price 500 USD)) (bind B-price (value price 1500 USD))
(bind B-mu (value memory-utility 100 score)) (bind B-pu (value price-utility 50 score))
(query memory-order (call compare B-memory A-memory))
(query price-order (call compare B-price A-price))
(query false-utility-comparison (call compare B-mu B-pu))
(query weighted-utility (call weighted-sum B-mu B-pu))''',
 [R('Keep raw attributes and different utility scales distinct','represented','Four quality identities; same-quality comparisons','Only A/B memory and price are in this fragment'),
  R('Align ranges, represent dependencies and aggregate multiattribute utility','not represented','weighted-sum unsupported; no cross-quality utility alignment','Disk values, C/D and independence/tradeoff relationships omitted')],
 'Does B’s 100 memory utility automatically outweigh its 50 price utility?',
 'No. Both are scores but their ranges represent different contributions to the evaluator’s goals. The DSL rejects direct comparison across these quality identities and has no weighted-sum account for them.',
 ('(bind B-price (value price 1500 USD))','(bind B-price (value price 400 USD))'),
 'The counterfactual B price becomes lower than A’s. B-pu remains 50 because no price-to-utility function connects them: this exposes a missing dependency, not a valid revised evaluation.',
 'A table containing raw attributes, utility functions, range-based tradeoffs, and independence conditions is adequate. Merely adding numeric fields would conceal the semantic obligations.',
 'This fragment directly tests operation-bearing dimensions but cannot represent the complete MAUT example. The external reference shows how an authored weight changes the ranking and explicitly refuses to attribute that weight to the book. A correct sum without independence and scale alignment is not coverage.', ['T06','D04','C01','C02'],kind='book-example-fragment',
 baseline_code='utilities = {"A": (0,0,100), "B": (100,50,50), "C": (0,100,0), "D": (100,50,0)}\nweights = (0.1, 0.5, 1.0)  # Memory 0.1 is authored; disk 0.5 illustrates the text.\nprint({name: sum(w*u for w,u in zip(weights, values)) for name,values in utilities.items()})\n# This assumes additivity; change weights[0] to 1.0 to see why unweighted totals mislead.')

case('TD',15,'Can a quantitative prediction remain separate from a hiring decision?',
 'Fourth edition, pp. 363–364 and 387, quantitative judgment',
 'Rating, ranking, classification and decision are different outputs. In this authored control, one candidate receives a predicted performance score of 80 and another 70 on the same declared scale. The comparison is computable; hiring criteria, uncertainty, and a choice rule are absent.',
 '''(dimension score "Predicted job performance under one model" (measured 0 100 score))
(bind first (value score 80 score)) (bind second (value score 70 score))
(decision hiring
 (subject "candidate hiring")
 (entity manager person "manager") (entity candidate-a object "first candidate offer")
 (entity candidate-b object "second candidate offer")
 (alternatives closed (option A (accept (ref manager) (ref candidate-a)))
  (option B (accept (ref manager) (ref candidate-b))))
 (policy unknown (basis "Performance predictions do not supply hiring criteria")))
(query prediction-order (call compare first second))
(query hiring-choice (call resolve hiring))
(query fitted-model (call regress first second))''',
 [R('Distinguish a score comparison from a decision','represented','compare succeeds; resolve is unresolved','Scores are stipulated predictions, not observed performance'),
  R('Represent cue combination, fitting, reliability and predictive validation','not represented','regress unsupported','No training cases, criterion, model fitting or performance measurements')],
 'Must the highest predicted performance score be the hired candidate?',
 'No. prediction-order is greater, but no rule connects that ordering to hiring. Other goals and constraints may matter. The runtime does not invent a maximizer.',
 ('(bind first (value score 80 score))','(bind first (value score 60 score))'),
 'The ordering reverses while hiring remains unresolved. That is the correct boundary when prediction and policy are separate.',
 'A prediction table plus a separate choice policy is adequate. Claims about formula superiority additionally need repeated comparable cases and held-out outcomes.',
 'The prediction/choice distinction is well preserved. The chapter’s evidence about human versus model judgment is not replicated, and no accuracy result follows from comparing two authored scores.', ['T06'])

case('TD',16,'Can competing moral evaluations be represented without installing one as the language default?',
 'Fourth edition, pp. 389–390 and 415–416, moral judgment and utilitarianism',
 'Baron endorses a utilitarian standard while recognizing competing principles. This control has two evaluators rank the same alternatives differently: one favors overall benefit, another a rule-based concern. These are authored people and alternatives; no substantive moral conclusion is asserted.',
 '''(dimension benefit "Overall benefit under one declared account" (ordinal low high))
(decision moral-choice
 (subject "competing moral standards")
 (entity consequentialist person "benefit evaluator") (entity rule-holder person "rule evaluator")
 (entity offer object "policy proposal")
 (alternatives closed (option adopt (accept (ref consequentialist) (ref offer)))
  (option decline (reject (ref consequentialist) (ref offer))))
 (context (compare (ref consequentialist) (ref adopt) (ref decline) (quality benefit) better))
 (context (prefer (ref rule-holder) (ref decline) (ref adopt)))
 (policy unknown (basis "No universal moral aggregation rule assumed")))
(query standards (call contexts moral-choice))
(query universal-answer (call resolve moral-choice))
(query obligation (call obligatory moral-choice))''',
 [R('Preserve disagreement between attributed value judgments','represented','compare and prefer keep their holders','The actual normative justifications are omitted'),
  R('Represent moral obligations and evaluate consequences under explicit standards','partially represented','Attributed rankings only; obligatory unsupported','Permission or preference cannot substitute for obligation or welfare aggregation')],
 'Does a disagreement between evaluators make the program invalid?',
 'No. The judgments concern different people and need not be collapsed. Resolution remains unknown; no ethical default is inferred from an operator name.',
 ('(ref decline) (quality benefit) better)','(ref decline) (quality benefit) worse)'),
 'The first evaluator’s comparison reverses without changing the second preference. The interpreter cannot infer whether either change is morally justified.',
 'An attributed standards-and-reasons account is adequate. Full evaluation needs the affected parties, consequences, rule scope, and any aggregation assumptions.',
 'The program preserves plural attributed evaluation. It does not encode utilitarianism or a rule-based moral theory merely by naming evaluators. Missing obligation and aggregation semantics must remain explicit; executing an ordered rule would not settle the normative debate.', ['T02','T07'])

case('TD',17,'Can equal allocation and need-based allocation remain different policies?',
 'Fourth edition, pp. 417–418 and 440, distributive fairness and justification',
 'The chapter compares allocation principles and their justifications. In this authored control, ten units can be split 5/5 or 8/2 between two recipients. The numbers encode allocations, not the claim that either is fair. Individual records retain the amounts; there is no allocation-level resource conservation or fairness rule.',
 '''(dimension resource "Allocated units" (ratio (unit 1 0)))
(bind equal-split (record (source "Authored allocation control")
 (first (value resource 5 unit)) (second (value resource 5 unit))))
(bind need-split (record (source "Authored allocation control")
 (first (value resource 8 unit)) (second (value resource 2 unit))))
(query first-benefit (call compare (call view need-split (label first)) (call view equal-split (label first))))
(query second-benefit (call compare (call view need-split (label second)) (call view equal-split (label second))))
(query allocation need-split)
(query fair (call fairness need-split))''',
 [R('Retain recipient-specific quantities and compare allocations locally','represented','Records and same-quality comparisons','Field names stand in for recipients; no authority or needs supplied'),
  R('Constrain resources and justify an allocation under a fairness standard','not represented','fairness unsupported; no total-resource constraint','Equality, need, contribution, and welfare rules are not encoded')],
 'Does improving the first recipient’s share imply that the allocation is fairer?',
 'No. The first receives more and the second less; the question needs a standard and relevant facts about the recipients. The runtime supplies neither.',
 ('(first (value resource 8 unit))','(first (value resource 9 unit))'),
 'The edited allocation totals eleven units but still parses. The DSL record is not an allocation object with a ten-unit feasibility constraint. This is a meaningful false acceptance.',
 'A typed allocation with named recipients, total supply, needs and a conservation check is the simplest adequate baseline.',
 'Quantities survive but the resource boundary and fairness relationships do not. The accepted eleven-unit variant proves that a generic record does not enforce allocation feasibility. Retaining the record is reasonable only as a fragment.', ['T07'])

case('TD',18,'Can individual and collective incentives be distinguished in a joint-action problem?',
 'Fourth edition, pp. 441–442, viewer-funded television; pp. 468–469 conclusion',
 'Public television illustrates benefiting from a common good while having an individual incentive not to contribute. The source supplies no payoff matrix. We therefore keep the donation/no-donation distinction with reasons for and against contributing, and leave numerical payoffs and equilibrium unspecified.',
 '''(dimension contribution "Viewer contribution" (nominal contribute withhold))
(decision television
 (subject "support public television")
 (entity viewer person "viewer")
 (alternatives closed (option give (answer (value contribution contribute)))
  (option keep (answer (value contribution withhold))))
 (context (support ? (ref give)))
 (context (oppose ? (ref give)))
 (policy unknown (basis "Baron motivates a public-good conflict without numeric payoff data")))
(query choices (call alternatives television))
(query reasons (call contexts television))
(query individual-choice (call resolve television))
(query joint-outcomes (call payoff-table television))''',
 [R('Preserve individual alternatives without inventing payoffs','represented','Typed alternatives and unknown policy','Reason contents remain unknown in the DSL, not in the source narrative'),
  R('Represent joint actions, public benefits, free riding and institutions','not represented','payoff-table unsupported; reason contents lost','No collective outcome function or rules for contributions')],
 'Do question marks here mean that the book says nothing about motives?',
 'No. The book gives intelligible individual/collective reasons, but this attempted program fails to structure them. The unknowns therefore mark translation loss, not absent source evidence.',
 ('(context (oppose ? (ref give)))','(context (oppose ? (ref keep)))'),
 'The reason target changes and parses, but the missing reason content makes substantive interpretation impossible. The altered relationship is visible even though a meaningful payoff model is absent.',
 'A qualitative joint-outcome table can preserve common benefit and individual cost without fabricated numerical payoffs.',
 'This is an inadequate representation of the actual dilemma: alternative identity is retained but essential incentive relationships are lost. A successful parser run must not count it as chapter coverage. A qualitative interaction model is needed before any strategic solver.', ['T07'],kind='book-example-fragment')

case('TD',19,'Can a future plan remain separate from execution and time preference?',
 'Fourth edition, pp. 471–472, crossword versus book writing; pp. 478–480, 482, discounting',
 'The chapter distinguishes current plans, later actions, recurring policies, and time preference. The crossword/book-writing example supplies that pressure. The DSL lacks generic write and solve actions, so this control uses accepting a study offer to demonstrate intention versus occurrence. It is explicitly not a translation of the crossword case.',
 '''(dimension utility "Dated goal value" (affine (util 1 0)))
(bind later-value (value utility 10 util))
(decision future
 (subject "future study commitment")
 (entity learner person "learner") (entity offer object "study offer")
 (define action (accept (ref learner) (ref offer)))
 (alternatives open (option study (ref action)))
 (context (intends (ref learner) (ref action) (time "tomorrow")))
 (policy unknown (basis "Authored control for planning, not an extracted writing action")))
(query intention (call occurrences future (label intends)))
(query done (call occurrences future (label occurs)))
(query dated-value (call discount later-value 1/10))''',
 [R('Separate future intention from reported execution','represented','intends and outer occurrence queries','Time label does not create a calendar relation'),
  R('Represent the actual actions, dated values, discounting and recurring policy','partially represented','Simplified action; discount unsupported','Fixed action vocabulary, no temporal utility transform or self-control model')],
 'Does mentioning tomorrow make later-value discounted or the action completed?',
 'No. Intention is retained, done is empty, and discount has no contract. The date phrase and numeric value are not linked by a temporal utility model.',
 ('(context (intends (ref learner) (ref action) (time "tomorrow")))','(context (occurs (ref action) (time "tomorrow") occurred))'),
 'The source claim becomes a reported future-dated occurrence. The runtime retains the claim rather than checking a real clock; this does not make it verified evidence.',
 'A dated plan and distinct event log suffice for lifecycle; intertemporal choice additionally needs a named discount model and action vocabulary.',
 'The basic intention/event separation works. The concrete source example is not represented because writing and crossword-solving have no generic action constructor. An accept-offer stand-in cannot count as full fidelity. Temporal choice and recurring plans remain gaps.', ['T08','D06'])

case('TD',20,'Can equal absolute risk reductions be separated from relative reduction and elimination?',
 'Fourth edition, p. 498, burglary-risk illustration; pp. 524–525 conclusion',
 'Baron compares reducing burglary probability from .20 to .19 and from .01 to zero. Both reduce probability by .01; relative changes differ, and only one eliminates the risk. Equal expected benefit additionally assumes the same loss valuation. Costs and introduced harms matter to choosing mitigation.',
 '''(dimension risk "Burglary probability magnitude" (ratio (probability 1 0)))
(bind high-before (value risk 1/5 probability)) (bind high-after (value risk 19/100 probability))
(bind low-before (value risk 1/100 probability)) (bind low-after (value risk 0 probability))
(query high-reduction (call difference high-before high-after))
(query low-reduction (call difference low-before low-after))
(query remaining-relative (call ratio high-after high-before))
(query eliminated-relative (call ratio low-after low-before))
(query mitigation-choice (call optimize-risk high-before))''',
 [R('Compute absolute and relative change separately','represented','difference and ratio produce distinct meanings','Ratio account lacks probability upper-bound semantics'),
  R('Choose mitigation using severity, affected parties, cost and displacement','not represented','optimize-risk unsupported','No loss valuation or marginal cost model'),
  R('Enforce coherent probability support','partially represented','Nonnegative ratio quality only','Values above one are accepted; this is not a full probability account')],
 'Are .20→.19 and .01→0 the same in every decision-relevant respect?',
 'No. Both differences are .01, but the fractions remaining are .95 and 0. The ratio representation permits these operations yet fails to bound probabilities above by one. The source also requires consequence valuation before equating benefits.',
 ('(bind high-before (value risk 1/5 probability))','(bind high-before (value risk 6/5 probability))'),
 'The invalid probability 1.20 is accepted by the ratio account. A bounded measured account would reject it but does not provide ratio/difference operations. This exposes a missing combined semantic contract.',
 'A bounded probability type with licensed differences/ratios plus a loss-and-cost model is adequate. A bare nonnegative number is weaker.',
 'The arithmetic distinction is demonstrated, but the model’s acceptance of 1.20 prevents calling it a sound general probability representation. Finite distribution masses elsewhere are bounded; this scalar ratio account is not. Mitigation choice remains outside the fragment.', ['T05','T07','D04'],kind='book-example-fragment')
