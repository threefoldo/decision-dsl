# Literature inventory v0.6 — all 47 numbered chapters drafted

The full reading and candidate-discovery pass is complete for **all 47 numbered chapters**
of the three foundation books: **Decision Quality 16/16, Thinking and Deciding (4e) 20/20,
and Reasoning with Concepts 11/11**. **Zero numbered chapters remain awaiting this pass.**
This version completes the 39 chapters outstanding in v0.5.

The cumulative inventory contains **343 concept candidates and 648 problem records**:
645 source-checked partial accounts and three located seeds from the supplementary fundamentals
booklet. It adds 208 candidates and 436 problem records and expands 20 existing seeds under their
original IDs. Repeated cases can have multiple chapter references; these totals are records,
not independent decision families or a coverage denominator.

**Full reading and drafting are complete; independent semantic admission, completeness review,
and DSL evaluation remain pending.** All representation, back-translation and execution verdicts
are unset. No grammar, runtime, notebook or experiment was changed or executed in this pass.

The boundary remains [Foundation v1.0](../../../../FOUNDATION-v1.0.md) and
[local-literature-v1](../../LOCAL-LITERATURE-v1.json): 42 source paths, 40 distinct byte contents
and 76 reading units. The **29 other units** include supplementary book material, papers and
fifth-edition excerpts; this completed chapter pass does not complete their inventories.
The [previous version](../v0.5/INVENTORY.md) and all earlier releases remain preserved.

## What the inventory records

The [concept records](CONCEPTS.json) distinguish a source claim from a proposed requirement.
Every candidate specifies operation inputs, operation meaning, output meaning and conditions
under which it applies. A dimension or domain therefore carries operational meaning; it is not
merely a field holding data. These contracts are candidates for language requirements, not newly
implemented DSL features.

The [problem records](PROBLEMS.json) preserve the question, givens, supplied reasoning,
conclusions, unknowns and meaning checks. Some chapters offer worked choices; others offer an
intermediate inference, an unanswered exercise, a reported experimental response, or a proposed
explanation. Each conclusion records its applicable replay obligation. When a text supplies no
unique choice, the inventory does not fill the gap just to make a program executable.

The [reading review](READING-REVIEW.json) records chapter dispositions, figures inspected,
source issues and the limits of the same-author review. Prior review notes retain their historical
scope; current chapter status is in [SOURCES.json](SOURCES.json).

## What the three books require us to preserve

Decision Quality connects framing, alternatives, information, values, reasoning and commitment.
The later chapters add the operations needed to generate alternatives, assess information,
make tradeoffs, reason through uncertainty, secure implementation and choose an appropriate
organizational decision process. A preferred action, a commitment by an authorized actor and an
observed outcome are distinct claims. An example can improve its frame without reaching a final
choice, and a sound decision can still have an unfavorable outcome.

Thinking and Deciding separates normative standards, descriptive observations and prescriptive
methods. Its cases require probabilities and evidence-generating processes; test selection and
observed test results; multiattribute preferences and elicitation methods; individual, collective
and moral objectives; and present versus future decisions. It also supplies qualitative reasoning:
a person can compare quantities or search for an alternative without having precise weights or
numbers. Observed responses and successful replay do not identify the actual psychological
mechanism that produced them.

Reasoning with Concepts connects dimensions and domains with conceptual regions, similarity,
categorization, entailment, defaults, generalization, induction, analogy and explanation. The
operations depend on their domain and assumptions. The draft retains formal conditions, ordinary
examples and counterexamples together so that a later representation cannot gain apparent
coverage by preserving only a label or an equation.

Across the books, preserve three boundaries: supplied reasoning versus an added reconstruction;
a source’s normative premise versus a measured fact; and the observed result versus a proposed
causal explanation. These are necessary checks on semantic compression and reverse translation.

## Chapter-by-chapter progress

Every row below has a full available-chapter reading and candidate-discovery draft, with
independent review pending. Counts show chapter links; a shared record can appear in several rows.
PDF ranges are one-based file pages. EPUB locations are member names in the locally supplied book.

| Unit | Chapter | Source location | Concept links | Problem links |
|---|---|---|---:|---:|
| DQ-CH01 | The Power of Decisions | index_split_008.html | 14 | 6 |
| DQ-CH02 | The Requirements for Decision Quality | index_split_009.html | 17 | 11 |
| DQ-CH03 | Getting to Decision Quality | index_split_010.html | 12 | 15 |
| DQ-CH04 | The Appropriate Frame | index_split_012.html | 10 | 8 |
| DQ-CH05 | Creative Alternatives | index_split_013.html | 5 | 4 |
| DQ-CH06 | Relevant and Reliable Information | index_split_014.html | 5 | 4 |
| DQ-CH07 | Clear Values and Tradeoffs | index_split_015.html | 5 | 5 |
| DQ-CH08 | Sound Reasoning | index_split_016.html | 6 | 6 |
| DQ-CH09 | Commitment to Action | index_split_017.html | 4 | 3 |
| DQ-CH10 | Biases and Traps in Decision Making | index_split_019.html | 7 | 9 |
| DQ-CH11 | Megabiases that Undermine DQ | index_split_020.html | 6 | 5 |
| DQ-CH12 | Achieving Quality in Strategic Decisions | index_split_021.html | 3 | 3 |
| DQ-CH13 | Achieving Quality in Significant Decisions | index_split_022.html | 6 | 3 |
| DQ-CH14 | The Amoco Unleaded Gasoline Decision | index_split_024.html | 3 | 2 |
| DQ-CH15 | Building Organizational Decision Quality | index_split_025.html | 5 | 4 |
| DQ-CH16 | Embarking on the DQ Journey | index_split_026.html | 8 | 1 |
| TD4-CH01 | What is thinking? | PDF 21–46 | 30 | 34 |
| TD4-CH02 | The study of thinking | PDF 47–76 | 25 | 39 |
| TD4-CH03 | Rationality | PDF 77–92 | 20 | 31 |
| TD4-CH04 | Logic | PDF 93–114 | 16 | 44 |
| TD4-CH05 | Normative theory of probability | PDF 119–152 | 8 | 16 |
| TD4-CH06 | Descriptive theory of probability judgment | PDF 153–176 | 7 | 19 |
| TD4-CH07 | Hypothesis testing | PDF 177–198 | 4 | 13 |
| TD4-CH08 | Judgment of correlation and contingency | PDF 199–214 | 5 | 12 |
| TD4-CH09 | Actively open-minded thinking | PDF 215–244 | 10 | 20 |
| TD4-CH10 | Normative theory of choice under uncertainty | PDF 249–272 | 6 | 14 |
| TD4-CH11 | Descriptive theory of choice under uncertainty | PDF 273–304 | 7 | 24 |
| TD4-CH12 | Choice under certainty | PDF 305–326 | 7 | 22 |
| TD4-CH13 | Utility measurement | PDF 327–356 | 7 | 24 |
| TD4-CH14 | Decision analysis and values | PDF 357–378 | 6 | 17 |
| TD4-CH15 | Quantitative judgment | PDF 379–404 | 7 | 20 |
| TD4-CH16 | Moral judgment and choice | PDF 405–432 | 7 | 23 |
| TD4-CH17 | Fairness and justice | PDF 433–456 | 7 | 24 |
| TD4-CH18 | Social dilemmas: Cooperation versus defection | PDF 457–486 | 7 | 26 |
| TD4-CH19 | Decisions about the future | PDF 487–512 | 7 | 23 |
| TD4-CH20 | Risk | PDF 513–542 | 8 | 27 |
| RWC-CH01 | Introduction | PDF 1–14 | 7 | 7 |
| RWC-CH02 | Conceptual Spaces as a Framework | PDF 1–26 | 16 | 12 |
| RWC-CH03 | Lexical Entailment in Conceptual Spaces | PDF 1–16 | 9 | 7 |
| RWC-CH04 | Induction as Knowledge-What | PDF 1–14 | 5 | 7 |
| RWC-CH05 | Reasoning Based on Expectations | PDF 1–24 | 9 | 12 |
| RWC-CH06 | Generics | PDF 1–20 | 7 | 8 |
| RWC-CH07 | Category-Based Induction | PDF 1–32 | 5 | 11 |
| RWC-CH08 | Analogies | PDF 1–24 | 5 | 9 |
| RWC-CH09 | Coherence | PDF 1–24 | 4 | 8 |
| RWC-CH10 | Essences | PDF 1–18 | 4 | 7 |
| RWC-CH11 | Conclusion | PDF 1–8 | 7 | 2 |

Reading-unit boundaries are retained. Front matter, references and part introductions assigned
to separate units are not silently included in a claim that every page of every book was processed.
For example, the fourth-edition part dividers lie in TD4-OTHER. RWC chapter PDFs have their own
file-page numbering. Chapter-linked examples may group related variants and remain partial accounts.

## Concrete checks for a later DSL evaluation

| Example | Record | Required distinction or operation |
|---|---|---|
| House-decision reframing | DQ-P01 | Preserve changing scope, givens, deferred decisions and the unknown final selection |
| Four-card task | TD-P05 | Select relevant tests without inventing the hidden observations |
| Diagnostic test value | TD-P08 | Whether information crosses an action threshold, rather than whether it changes belief at all |
| Linda conjunction example | RWC-P45 | Preserve task interpretation, event inclusion and distinct chapter formulations |
| Rescue spending | TD-P327 | Include feasible alternative uses of money and the explicit valuation premise |
| Crossword versus book deadline | TD-P03 | Preserve present/future conflict without fabricating utilities or a chosen action |
| Burglary-risk reduction | TD-P12 | Compare marginal benefits, costs and added risks; retain unknown optimal spending |
| Two vases with identical insurance payments | TD-P465 | Compare identical event coverage and indemnity while separating monetary consequences from consolation. |
| Known risk A and an upper bound for risk B | TD-P453 | Separate best estimates, uncertainty bounds, calibration assumptions and the chosen policy rule. |
| Personal rules, exceptions and compensatory punishment | TD-P441 | Represent rules over future situations, proposed exceptions and consequences of rule failure. |
| French dinners, coupon windows and Halloween variety | TD-P443 | Preserve temporal sequence and framing; do not infer a welfare error from a preference difference alone. |

## Source issues and review limits

There are **65 recorded source issues**, 56 added in this version. They include ambiguous
premises, incomplete applicability conditions, conflicting variable names, numerical discrepancies
and qualifications needed for a conclusion. These are separately recorded source-review findings,
not established DSL defects. The source statement, reviewer analysis and proposed disposition
remain distinguishable. Literal replay must not silently repair a source error.

Examples include payoff sign or gross/net ambiguity, a risk-spending table whose supplied inputs
do not reproduce its totals, and probability/utility comparisons that require additional domain
conditions. Figures and tables were inspected where extraction omitted their meaning or an apparent
inconsistency required checking the printed page. This is not an independent proof audit or
revalidation of every cited study. Historical medical, legal and financial examples remain attributed
textbook accounts; they are not current recommendations.

The [bias index](BIAS-INDEX.json) retains 53 named occurrences and 52 distinct labels from Baron's
Table 2.1. Later chapters supply relevant candidate evidence, but names do not automatically become
complete admitted requirements. Definition matching and case admission remain open.

## Remaining work within the foundation

1. Independently review source fidelity, concept identity, atomicity and chapter completeness;
   check grouped variants and repeated examples before forming an acceptance denominator.
2. Resolve each source issue or specify how its ambiguity constrains a valid evaluation.
3. Complete inventories for the other 29 registered units before claiming the full local boundary.
4. Freeze the admitted inventory, then evaluate versioned DSL representations, source-blind reverse
   translations and execution where the source supplies applicable reasoning and conclusions.

These are later review and evaluation stages. None of the 47 numbered chapters is left awaiting
the source-reading and candidate-discovery pass requested here.

## Provenance and preservation

The [manifest](MANIFEST.json) pins the foundation, source scope, prior inputs and version-local
artifacts. The [checks](CHECKS.json) validate source hashes and locations, identifiers, operation
contracts, reading dispositions, bidirectional links, prior releases and local document links.
They also verify preservation of the 111 existing notebooks and frozen experiment dependencies.
They do not establish scientific correctness or passing DSL coverage.

Only this version’s eight files and the two navigation pages are authored by this pass.
Foundation v1.0, the original inventory method, earlier inventories, source files, data, runtime
and experiments remain unchanged.
