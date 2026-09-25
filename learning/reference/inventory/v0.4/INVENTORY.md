# Literature inventory v0.4 — chapter 3 of DQ and Baron

This draft adds full reading and candidate discovery for **Decision Quality chapter 3,
“Getting to Decision Quality,” and Thinking and Deciding (4e) chapter 3, “Rationality.”**
It adds **26 concept candidates and 46 problem records**, bringing the cumulative totals to
**114 concept candidates and 163 problem records**.

Across the three foundation books, **6 of 47 chapters now have a full reading and inventory draft;
41 still need that pass**. These are reading milestones. None of the six has a final completeness
verdict, and this draft makes no DSL coverage or execution claim.

The scope remains [Foundation v1.0](../../../../FOUNDATION-v1.0.md) and the unchanged
[local-literature-v1 source set](../../LOCAL-LITERATURE-v1.json). Earlier inventories,
notebooks and experiments remain unchanged. The [previous draft](../v0.3/INVENTORY.md)
contains the chapter-1/2 work carried forward here.

## What the chapters require us to preserve

DQ chapter 3 distinguishes **opening a decision from resolving it**. Its software-failure example
starts with a client’s allegation, opens an inquiry into software versus installation, and raises
conditional choices about repair, compensation, other customers and the response team. No final
response is selected. A faithful representation must retain these dependencies and unresolved
questions rather than invent a diagnosis or an action plan.

The chapter also makes the **decision process itself an object of choice**. An agenda schedules
which decisions to address. Diagnosis examines five dimensions—magnitude, organizational complexity,
analytical complexity, content challenge and likely traps—and guides facilitation, analysis,
iterative appraisal or dialogue. Those dimensions have operations and applicability conditions,
but no numeric scales or universal aggregation formula. The diagrams do not license measuring their
pixel positions to manufacture thresholds. See DQ-C029–039 and DQ-P27–39 in the
[concept](CONCEPTS.json) and [problem](PROBLEMS.json) records, grounded in
[the DQ EPUB](<../../Decision Quality/Decision Quality (Carl Spetzler, Hannah Winter etc.).epub>),
member `index_split_010.html`, including Figures 3.1–3.3.

One category needs care: **quick does not mean unimportant**. The source includes urgent emergencies
among quick decisions, while strategic means important and complex. The five-axis tailoring diagram
starts at significant, so it addresses deliberative decisions. Its advice cannot be turned into
a requirement to postpone an urgent response for a full analysis.

Baron chapter 3 makes appraisal **relative to a person, time, beliefs, goals and method**. A person
may reason coherently from a false belief; that does not validate the belief. Goals can change,
several methods can be equally good, and stopping a search for lack of time need not produce
certainty. Emotions can enter as evidence, goals, behavioral influences or anticipated consequences.
These roles may coexist but should not be collapsed. See TD4-C052–061 in the
[concept records](CONCEPTS.json), grounded in the [Baron PDF](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf),
printed pp. 61–70 (PDF pp. 77–86).

The discussion of self-deception adds a further distinction: **a belief’s truth, evidential support,
and practical consequences are different appraisals**. A fast clock may induce urgency, but does
not make its displayed time accurate. A comforting belief may have an emotional benefit without
becoming justified. The author considers local exceptions while recommending truth-seeking as a
general policy, partly because exceptions are hard to recognize and less deceptive alternatives
may exist. See TD4-C062–066 and TD-P103–113, printed pp. 70–75 (PDF pp. 86–91).

These remain attributed theories and examples. A source account can be represented even when it is
incomplete, mistaken, emotionally influenced or normatively criticized. Preserving the text does
not require adopting the author’s theory as the DSL’s universal standard.

## Progress

| Foundation book | Chapters | Full reading and draft | Still needing a full pass |
|---|---:|---:|---:|
| Decision Quality | 16 | 3 | 13 |
| Thinking and Deciding, 4e | 20 | 3 | 17 |
| Reasoning with Concepts | 11 | 0 | 11 |
| **Total** | **47** | **6** | **41** |

RWC chapter 3 has selected passages checked and is included among the 41 unfinished chapters.
The older chapter notebooks are illustrative probes, not completed inventory reviews.

The full local boundary still comprises 42 source paths, 40 distinct byte contents and 76 reading
units. Six units are fully read with drafts pending review, two have selected passages checked,
23 have existing seeds only, and 45 are not started. Of 163 problem records, **138 are source-checked
partial accounts and 25 remain located seeds**. No representation, back-translation or execution
verdict is set.

The [reading review](READING-REVIEW.json) records dispositions for every chapter section, footnote,
endnote and figure. DQ’s three figures were inspected directly. Baron’s full printed pp. 61–76
were read, including the blank last page. The [bias index](BIAS-INDEX.json) carries forward the
53 table occurrences from chapter 2; this pass does not turn those mentions into complete definitions.

## New candidate requirements

Each candidate has a source locator, an attributed source claim, a proposed framework requirement,
operation inputs and result meaning, applicability conditions, and linked problem records. The
contracts describe meanings to test later; they do not claim the current DSL implements them.

| ID | Candidate meaning |
|---|---|
| DQ-C029 | Declaring a decision initiates deliberation without making the choice |
| DQ-C030 | A decision agenda orders and schedules several decision processes |
| DQ-C031 | Completing process steps or avoiding biases does not certify the destination |
| DQ-C032 | Five diagnosis dimensions characterize different process needs |
| DQ-C033 | Effort categories depend on urgency, importance and complexity |
| DQ-C034 | Organizational and analytical complexity call for different support |
| DQ-C035 | Content can be unavailable, hard to access or disputed among experts |
| DQ-C036 | An appraisal cycle uses current quality gaps to direct further work |
| DQ-C037 | Dialogue separates decision authority from preparatory work |
| DQ-C038 | Diagnosis guides process adaptation and whether professional help is needed |
| DQ-C039 | Familiar and unfamiliar traps require different anticipatory work |
| TD4-C052 | Rationality can be appraised relative to a person’s beliefs and goals at a time |
| TD4-C053 | Rationality concerns methods, permits degrees and need not single out one best method |
| TD4-C054 | Search sufficiency trades information and option gains against effort and deadlines |
| TD4-C055 | Fair search and inference differ from the prescription to seek opposing evidence |
| TD4-C056 | Individual and collective perspectives can give different rationality appraisals |
| TD4-C057 | Emotion can be evidence, a valued experience and a behavioral influence |
| TD4-C058 | Control of emotion is a separate, costly decision with limited feasibility |
| TD4-C059 | Indirect commitment effects can reverse short-run and long-run appraisals |
| TD4-C060 | Anticipated emotions are consequences whose evaluation can change with beliefs |
| TD4-C061 | Confidence should track evidence without requiring numerical probability |
| TD4-C062 | Truth can serve decisions, be a goal itself, or conflict with other goals |
| TD4-C063 | Self-deception involves belief acquisition and unacknowledged selection of its basis |
| TD4-C064 | A beneficial exceptional case need not justify a general self-deception policy |
| TD4-C065 | Goals need not reduce to the holder’s future emotional experience |
| TD4-C066 | A rationality diagnosis can err in either direction and needs an explicit purpose |

## Source problems and evaluation obligations

The [problem records](PROBLEMS.json) distinguish premises, supplied reasoning, conclusions,
unknowns and meaning checks. Supplied conditional reasoning needs replay under its conditions;
an unanswered question needs to stay unanswered in the extracted source account. A later solution
must be identified as the solver’s contribution. Reported findings and plausible mechanisms have
different evidential status even when they occur in the same example.

| Examples | IDs | Meaning to preserve |
|---|---|---|
| Lunch declaration, CEO delegation, software-failure cascade | DQ-P25–27 | Open questions, assigned work, allegations and conditional dependencies; no invented final choice |
| Technology agenda, Toronto destination, false binary | DQ-P28–30 | Scheduling versus resolving, process completion versus goal achievement, and nonexhaustive alternatives |
| Acquisition versus hiring; quick and significant decisions | DQ-P31–33 | Context-dependent effort, urgency, and typical rather than mandatory durations |
| Technology replacement, movie portfolio, capacity choices | DQ-P34–36 | Three unanswered strategic prompts; the $90 million budget supplies no per-film costs or portfolio answer |
| Complexity map, new-country content, process tailoring | DQ-P37–39 | Qualitative dimensions with operational implications, missing content, and justified process adaptation |
| Course search and registration deadline | TD-P84–85 | Search over goals/options/evidence, fair inference, stopping cost and residual uncertainty |
| False threat premise and investment-adviser outcomes | TD-P86–87 | Conditional method appraisal without validating premises; decision-time information held fixed |
| National-product focus and deterrence objection | TD-P88–89 | Multiple goals, differing perspectives, commitment arguments and tentative historical attribution |
| Happiness goal revision and uneasy feelings | TD-P90–91 | Revisable goals and emotion as qualified evidence |
| Parachute experience, lottery adaptation and posthumous goals | TD-P92–94 | Attributed temporal effects and goals beyond the holder’s later emotional experience |
| Teacher/athlete effects, acting and regulation effort | TD-P95–97 | Role-dependent effects and limited, costly control |
| Ultimatum offer | TD-P98 | Immediate $1 versus $0 payoff, separate reported rejection, and conditional reputation benefits |
| Stock regret, smoking appraisal, panic and vaccination guilt | TD-P99–102 | Anticipated rather than observed emotions, intermediate belief changes and conditional preference changes |
| Pascal, life-course influence, fast clock and selective evidence | TD-P103–106 | Acquisition history, motive and awareness; truth distinct from practical effect |
| Marital commitment, athletic confidence, withheld news and hazards | TD-P107–110 | Possible benefits, alternative means and costs; no automatic general policy |
| Ego-threat game, excluded record and diagnostic error | TD-P111–113 | Study conditions, measured responses, tentative causes and costs of both misclassification directions |
| Hypothetical logic counterexample | TD-P114 | Goal-based method criterion, explicitly hypothetical and not advice to abandon logic |

The ultimatum example is a particularly useful check. Its immediate rules give a responder $1 on
acceptance and $0 on rejection. The text then proposes that a visible refusal could improve future
offers if another person expects the same response later. A representation must not insert those
future interactions into the original game’s rules, or turn the proposed anger/reputation mechanism
into an observed cause. The source’s further evolutionary explanation is also qualified.

Medical, financial and historical examples here are analyzed as textbook accounts. Their cited
studies have not been independently rechecked or added to the local source collection.

## Refinements to inherited records

**DQ-C001 now makes the information condition explicit.** Outcomes alone cannot establish original
decision quality, and luck should not rerate a fully known decision-time basis. But Baron also says
outcomes can provide evidence when quality is otherwise uncertain. The earlier distinction must
not become a universal ban on learning from outcomes. TD-P87 preserves both parts of the passage.

**TD4-C050 now incorporates chapter 3’s adaptive-preference evidence.** The phonograph-record example
reports lower desirability after exclusion. The chapter considers both helpful adjustment to reality
and giving up too easily. The existing requirement is enriched rather than duplicated; the old
unresolved chapter-2 example remains distinct from the later study account.

**TD4-C029 now explicitly distinguishes formal rules from the author’s criterion.** The opening
logic-violation example is a hypothetical argument about what rationality means, not evidence that
violating logic is generally useful. TD-P114 records that condition.

The review also distinguishes implementation commitment, board authority, and strategic credibility;
reuses the functional-benefit versus causal-explanation distinction; and retains separate operations
for quality sufficiency, iterative appraisal, method choice and search stopping. These are bounded
same-author comparisons, not a completed cross-source identity review or a new grammar design.

## Limits and preservation

The earlier three source issues remain unresolved; no additional mathematical or typographical
defect is claimed in this pass. Theory-specific qualifications are preserved in the individual
records. Completeness, atomicity, source fidelity, variant boundaries and independent admission
remain open for all six chapter drafts, alongside inventory work on the remaining units.

The [manifest](MANIFEST.json) pins source scope, earlier inputs and this version’s artifacts. The
[checks](CHECKS.json) verify IDs, bidirectional references, source locators, image members, links,
source hashes and file preservation. Foundation v1.0, prior drafts, all 111 notebooks, experiments,
data and runtime code remain unchanged. Only the two navigation pages are updated to point here.
