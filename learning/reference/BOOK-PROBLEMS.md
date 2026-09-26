# Initial register of problems located in the books

**V2.0 status:** retained source-discovery register. Select cases with an explicit selection
for reconstruction, and preserve the distinction between observed choices, recommendations and
authored controls under [Foundation v2.0](../../FOUNDATION-v2.0.md).

**Foundation baseline: [v1.0](../../FOUNDATION-v1.0.md)**, source scope `local-literature-v1`.
These book and booklet seeds cover only part of the [fixed local collection](LOCAL-LITERATURE.md).
Future case reviews must compare LLM back-translations with the original text and, where the text
supplies reasoning and a conclusion, execute that reasoning to reproduce the conclusion. Keep
missing reasoning explicit and the expected conclusion separate from resolving premises.

This register supports the [DSL coverage checklist](DSL-COVERAGE-CHECKLIST.md). It contains **discovery seeds**, not the complete inventory. No entry below has been admitted as a passing complete book-coverage case. The [chapter notebooks](../notebooks/decision-dsl/theory-coverage/README.md) now include source-grounded fragments of some examples, alongside explicitly authored controls, with their losses assessed in the [coverage review](CHAPTER-COVERAGE-REPORT.md). These fragments do not establish complete case coverage. Full statements, source boundaries, and distinct variants still need case-level extraction and admission. PDF references use printed book pages. DQ uses chapter, named section, and an internal EPUB anchor, without inventing print-page mappings. Chapters and source files are linked from the guides.

| Seed ID | Book and source location | Located problem or example | Relevant framework families | Access / next extraction need |
|---|---|---|---|---|
| DQ-P01 | DQ ch. 4, “An Extended Example: The House Decision” through “The Decision Hierarchy”; `index_split_012.html#filepos154040` | Carl and Leitha's house decision and its decision hierarchy | D01, D02 | Full source available, case sections read, figure 4.2 inspected; preserve successive frames and controllable given/current/deferred decisions |
| DQ-P02 | DQ ch. 5 opening and “The Strategy Table”; `index_split_013.html`, section anchor `filepos186787` | SDG's office move and a strategy table for related choices | D01, D02 | Full source available, opening and table section read, figure 5.2 inspected; preserve the three whole alternatives and compatibility constraints on composed choices |
| DQ-P03 | DQ ch. 6–8, Michael sections; `index_split_014.html#filepos214468`, `index_split_015.html#filepos249238`, `index_split_016.html#filepos277578` | Michael's current-job versus startup choice, with uncertain outcomes and value tradeoffs | D03–D05, T05–T06 | Full source available, linked sections read, figure 8.3 inspected; extract one staged case, preserving conditional probabilities, even swaps, time preference, and the distinction between cash and equivalent value |
| DQ-P04 | DQ ch. 13, “The DQ Appraisal Cycle in Action: Robin's Career Crossroads”; `index_split_022.html#filepos469570` | Robin's career choice, appraisal, and downstream decisions | D02, D05, D07, T08 | Full narrative read and figures 13.3–13.5 inspected; preserve initial, pessimistic, and reconsidered beliefs, later job-search choices, and commitment before any observed job outcome |
| DQ-P05 | DQ ch. 14, “Getting Started on the Unleaded Decision” through “The Bottom Line”; `index_split_024.html#filepos506463` | Amoco's unleaded gasoline decision and the market-test alternative | D02–D05, D08, T04 | Full narrative read and figure 14.6 inspected; preserve expert disagreement, the new test alternative and board authorization, projected rather than realized benefits, and unstated model details |
| DQ-P06 | DQ ch. 11, “Megabias #4: Comfort Zone”; `index_split_020.html#filepos408314` | A printer project focuses on hardware while consumables may drive most of its value | D01, D03, D07 | Section read; preserve the authors' hypothetical example and the mismatch between participants' expertise and consequential uncertainty; do not invent a product or dataset |
| DQ-P07 | DQ ch. 12, “Advantages of the DDP,” “Full Speed Ahead”; `index_split_021.html#filepos443345` | An oil-sands project revises a repeatedly rejected extraction-and-refining proposal into a more modest project with outsourced refining | D01, D02, D06, D07 | Narrative read; preserve lease timing, changed team and frame, intermediate board guidance, and the resulting authorization; no complete numerical cost model is supplied |
| TD-P01 | Baron 4e ch. 2, pp. 31–32 | Comparing frequencies of two exact birth-order sequences | T02, T03 | Full source available and passage read; retain independent, equally likely births and distinguish an exact sequence from a class of sequences |
| TD-P02 | Baron 4e ch. 18, pp. 441–442 | Supporting viewer-funded television despite incentives not to contribute | T07 | Full source available and passage read; do not invent payoff numbers or repeated-game assumptions |
| TD-P03 | Baron 4e ch. 19, pp. 471–472 | Immediate crossword activity versus working on the book | T08 | Full source available and passage read; distinguish plan, present choice, and later consequence without inventing a discount function |
| TD-P04 | Baron 4e ch. 1, pp. 7–8 | Choosing an elective: suggested course, workload concern, and search for another course | T01, D02–D04 | Passage read; preserve the discovery of goals and evidence as well as options; the narrative does not give a final choice |
| TD-P05 | Baron 4e ch. 4, pp. 88–89 | Four-card selection: test a vowel-to-even-number rule | T02, T04 | Passage read; separate the conditional from its converse, possible hidden faces, selected tests, and the supplied solution |
| TD-P06 | Baron 4e ch. 5, pp. 121–123 | Posterior probability after a positive mammogram | T03 | Passage read; retain prior 0.10, likelihoods 0.90 and 0.20, and the direction of conditioning; historical teaching assumptions, not current clinical data |
| TD-P07 | Baron 4e ch. 7, pp. 177–179, table 7.1 | ET scan distinguishes popitis from flapemia without changing treatment for the most likely disease | T04, T05, D03 | Passage read; preserve fictional diseases, equal seriousness/treatability assumptions, test results, and contingent treatment; information and decision value differ |
| TD-P08 | Baron 4e ch. 7, pp. 178–180, tables 7.2–7.3 | Umphitis test with no treatment change, followed by a variant where a negative result changes treatment | T03–T05 | Passages read; keep both variants linked and preserve the changed premises; do not mix the 0.8 and 0.7 prior cases |
| TD-P09 | Baron 4e ch. 14, pp. 349–351, table 14.1 | Compare four computers by memory, disk, and price utilities | T06, D04–D05, C01–C02 | Passage read; preserve raw quantities, utility scales, ranges, weights, independence assumptions, and the dependency counterexample |
| TD-P10 | Baron 4e ch. 11, p. 263 | Preference between certain $30 and an 80% chance of $45, then between scaled probabilities | T05, T06 | Passage read; preserve the two choice sets and shared outcomes; distinguish observed preference patterns, expected-utility constraints, and decision weights |
| TD-P11 | Baron 4e ch. 8, pp. 183–184, table 8.1 | Relationship between the heights and weights of five children | T04, C01, C10 | Passage read; preserve paired measurements and units; a predictive association is not an intervention model |
| TD-P12 | Baron 4e ch. 20, p. 498 | Successive burglary-risk reductions with increasing mitigation cost | T05, D04–D05 | Passage read; distinguish probability levels, absolute reductions, marginal cost, and harm valuation; the illustration is not an evaluated real-world policy |
| RWC-P01 | RWC ch. 3, pp. 47–49 | Spatial prepositions relative to a landmark | C01, C05 | Full chapter local; preserve the spatial relation and contextual boundary; inspect formulas separately |
| RWC-P02 | RWC ch. 6, pp. 85–86 and subsequent analysis | Generics such as ducks laying eggs and sharks killing people | C04, C07 | Full chapter local; separate generic interpretation from universal or frequency claims |
| RWC-P03 | RWC ch. 7, pp. 129–131 | Whether classifying one vessel as a vase supports classifying another as a vase | C04, C08 | Full chapter local; distinguish inference-strength judgments from the underlying classification task |
| RWC-P04 | RWC ch. 8, §§8.6–8.8 | Object-property, action, and part-whole analogies | C09 | Full chapter local; split into cases where the preserved relation changes, not merely where nouns change |
| RWC-P05 | RWC ch. 9, pp. 163–166 | Correlated strawberry properties and a component interpreted as ripeness | C02, C10 | Full chapter local; preserve the distinction between dependence, interpretation, and causal explanation |

Source records: [Decision Quality](<Decision Quality/SOURCES.json>), [Thinking and Deciding](<Thinking and Deciding/SOURCES.json>), [Reasoning with Concepts](<Reasoning with Concepts/SOURCES.json>). The register now has 24 main-book discovery seeds: seven DQ, twelve Baron fourth edition, and five RWC. They are not a complete chapter-by-chapter problem inventory. DQ-P01–DQ-P05 retain their identities with full EPUB evidence replacing excerpt-only access. TD-P01–TD-P03 retain their IDs because the same examples were verified in the fourth edition; their earlier fifth-edition opening references remain in the archived preview guide.

For each extracted case, record the source-defined problem first, independently of the current grammar. Only then map its facts and relationships into the frozen DSL. A book's proposed explanation, a participant's answer, and our representation are separate artifacts. A bias example is successfully represented when the relevant reasoning and departure from a standard are preserved; the representation must not silently repair the person into a different case.

For now, the milestone is the framework in the checklist. This register provides concrete anchors for that framework and a place to grow the later evaluation set. It establishes no coverage percentage.

## Supplementary booklet examples

These three seeds come from the [Decision Education Foundation booklet](<Decision Quality/FUNDAMENTALS-NOTES.md>). They help clarify framework requirements but **do not count as cases from the 2016 Decision Quality book**. Page references apply to the 2009 copy; its PDF page is printed page + 1.

| Seed ID | Source | Located example and required distinction | Families | Remaining extraction need |
|---|---|---|---|---|
| DQF-P01 | Printed p. 3 | Bernard recounts others' decisions while overlooking his own opportunity to choose | D01, T01 | Separate his retrospective account, described actions, and authors' interpretation; do not invent motives or alternative actions |
| DQF-P02 | Printed p. 9 | Buying a used car: past sale prices, unknown present problems, and future resale value | D03, T03 | Preserve observation versus uncertainty and their times; the source does not supply particular cars, prices, or probabilities |
| DQF-P03 | Printed pp. 20–21 | A young person's exchange-year decision and the distinction between parental veto, partnership, and coaching | D06, D07 | Preserve role variants as explanatory alternatives; do not invent a particular family's agreement or completed decision |

These remain discovery seeds without DSL verdicts, like the main-book entries.
