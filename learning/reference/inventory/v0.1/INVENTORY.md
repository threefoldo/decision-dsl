# Working inventory v0.1

This draft turns the [v1.0 foundation](../../../../FOUNDATION-v1.0.md) into records that can be
completed and reviewed against the fixed local literature. It is not a coverage evaluation.
The [inventory method](../README.md) explains the fields, reading states, and completion rules.

| Record | Current state |
|---|---|
| Source accounting | All 42 paths / 40 distinct byte contents mapped to 76 reading units |
| Existing framework families | 26 inherited candidates; not atomic requirements |
| Concept requirements | 17 new candidates checked against selected original passages |
| Problem register | 30 records: 26 located seeds and four selected source accounts |
| Complete source units | None; 48 not started, 24 with existing seeds only, four with selected passages checked |
| DSL acceptance results | None added; representation, back-translation, and execution verdicts remain unset |

The original 27 problem seed IDs are retained. `TD-P04` has a fuller account, and `DQ-P08`,
`RWC-P06`, and `CO-P01` are newly located source examples. This is an initial populated inventory,
not the complete inventory required for a final acceptance claim.

## Four source accounts that clarify the evaluation contract

### TD-P04: an unfinished decision still contains supported conclusions

Baron's hypothetical student has one elective slot. A friend recommends Soviet-American relations;
the student likes the subject but learns about substantial reading and a twenty-page paper. In
light of existing computer-science assignments and the newly recognized workload goal, the student
rejects that course. Another modern-history course comes to mind, but its lighter workload is only
a possibility; the student seeks someone who has taken it.

There is no final course selection. There is a supplied rejection with a reason, and a subsequent
search step. A faithful representation preserves that progress without inventing numerical
preferences or turning the second course into a selected option. The execution obligation applies
to the supported rejection even though the larger choice remains open. A back-translation must
retain the difference between the friend's report and the student's unverified expectation.

Source: [Thinking and Deciding, fourth edition](<../../Thinking and Deciding/thinking-and-deciding-fourth-edition.pdf>),
printed pp. 7–8 / PDF pp. 23–24, course example and its search-inference analysis. This check does
not inventory the rest of chapter 1. See `TD4-C001`–`TD4-C004` in [concepts](CONCEPTS.json).

### DQ-P08: the author supplies reasoning that the actors do not

The drug-company example reports an investment, a successful treatment and early profits, followed
eight years after release by serious adverse effects, deaths, withdrawal, and lawsuits. The
authors explain why this changing outcome history cannot by itself determine the original decision's
quality: it does not disclose what the executives considered when deciding.

The source supports an author-level appraisal argument. It does not supply the executives' original
reasoning. The DSL should preserve both the known outcome history and the missing decision-time
account. It should be able to express the authors' conclusion without claiming to recover management's
motivation or labeling the investment good or bad from outcomes alone.

Source: [Decision Quality EPUB](<../../Decision Quality/Decision Quality (Carl Spetzler, Hannah Winter etc.).epub>),
chapter 1, `index_split_008.html`, “Decisions versus Outcomes,” drug-company example and surrounding
argument. No printed page mapping is asserted. See `DQ-C001`–`DQ-C004` in [concepts](CONCEPTS.json).

### RWC-P06: matching a conclusion must preserve the rule and proposition

Chapter 3 gives two conjunction examples. One starts with John opening a door and entering a room,
and concludes that he entered the room. The other starts with a table being big and round, and
concludes that it is big. The book names conjunction elimination as the rule in both cases.

These are source-presented logical examples, not observed human thought processes. The executable
account must use the rule on the premise and retain the full concluding proposition. Copying the
expected answer or returning only an entity name would not suffice. The nearby lexical examples
also prevent treating this grammatical rule as an explanation of all meaning-based inference.

Source: [Reasoning with Concepts, chapter 3](<../../Reasoning with Concepts/c002200_9780262053419.pdf>),
printed pp. 38–39 / PDF pp. 2–3, §3.1.1, examples 3.1–3.4. The two conjunction instances are retained
as variants of one problem family. See `RWC-C001`–`RWC-C002` in [concepts](CONCEPTS.json). A separate
candidate, `RWC-C003`, draws on the conceptual-revision discussion on printed pp. 42–43.

### CO-P01: a domain operation changes what the result can mean

The conceptual-spaces implementation paper uses projection of an apple concept onto its color
domain to illustrate focus on typical apple color. It describes projecting the core, removing
irrelevant weights, and retaining the specified maximum membership and sensitivity.

A representation must identify the retained domain and the information discarded. A match to the
projected color property does not establish membership in the original apple concept. The passage's
qualitative conclusion is a task the framework must support, but the illustrative sentence supplies
no numerical apple core. Additional normalization details must be resolved before claiming a fully
specified numerical projection; no missing values or rules have been supplied in this inventory.

Source: [Bechberger–Kühnberger paper](<../../Concept operations/Bechberger-Kuehnberger-2018.pdf>),
PDF p. 6, §2.3, “Subspace Projection.” The inventory question paraphrases the explanatory example;
it is not a quoted exercise. See `CO-C005` in [concepts](CONCEPTS.json). Other candidates use the
paper's domain metric, fuzzy membership, approximation, and cut definitions on PDF pp. 2–6.

## Candidate concept requirements

These requirements were written from the listed passages without consulting the runtime's outputs
or treating its current vocabulary as a limit. Each JSON record includes a proposed meaning,
operation inputs/result/applicability, and an explicitly authored contrast. Review is by the same
assistant; no candidate has a DSL verdict.

| ID | Meaning to preserve | Operation |
|---|---|---|
| TD4-C001 | Search distinguishes possibilities, evidence, and goals | Extend the appropriate part of the account during search |
| TD4-C002 | Attributed evidence differs from an unverified expectation | Compare the support for two workload assessments |
| TD4-C003 | Qualitative reasons support a rejection without numerical thresholds | Apply the source-stated reason to the first option |
| TD4-C004 | Intermediate conclusions remain executable in an unfinished decision | Advance the partial reasoning account |
| DQ-C001 | Decision-time quality is distinct from later outcomes | Assess what the outcomes establish about the original decision |
| DQ-C002 | Outcome chronology and appraisal perspective survive compression | Reconstruct or query the sequence and its attributions |
| DQ-C003 | An unknown appraisal differs from an unknown outcome | Identify why a quality appraisal is unsupported |
| DQ-C004 | Narrator reasoning is distinct from the actors’ missing reasoning | Separate the reasoning accounts and their conclusions |
| RWC-C001 | Conjunction elimination preserves proposition content | Eliminate the other conjunct |
| RWC-C002 | Lexical entailment is not explained by grammatical conjunction alone | Derive the appropriate kind of entailment |
| RWC-C003 | Revising a concept differs from revising an individual fact | Revise the attributed classification structure |
| CO-C001 | Domain structure and weights determine the distance operation | Compute or specify the declared mixed distance |
| CO-C002 | Concept regions can encode cross-domain dependence | Represent joint membership or change the geometric account |
| CO-C003 | Fuzzy membership has explicit parameters and is not probability | Evaluate the declared membership function |
| CO-C004 | Intersection can introduce an explicit approximation | Compose concepts under the specified formalization |
| CO-C005 | Projection selects domains and changes what the result describes | Project onto the specified subspace |
| CO-C006 | An axis-parallel cut retains its shared boundary | Split each cuboid with the declared inequalities |

## Complete reading-unit register

This table accounts for the fixed source set, not for complete reading. An existing seed or selected
passage marks progress without closing the unit. Requirements and problems must still be discovered
throughout each unit. No source is excluded because it is difficult to represent or lies outside the
three main books. Exact file hashes, byte-copy links, page spans, EPUB members, and text extents are in
[sources](SOURCES.json).

| Unit | Available source / part | Inventory state |
|---|---|---|
| DQ-CH01 | [The Power of Decisions](../../Decision%20Quality/Decision%20Quality%20%28Carl%20Spetzler%2C%20Hannah%20Winter%20etc.%29.epub) | selected_passages_only |
| DQ-CH02 | [The Requirements for Decision Quality](../../Decision%20Quality/Decision%20Quality%20%28Carl%20Spetzler%2C%20Hannah%20Winter%20etc.%29.epub) | not_started |
| DQ-CH03 | [Getting to Decision Quality](../../Decision%20Quality/Decision%20Quality%20%28Carl%20Spetzler%2C%20Hannah%20Winter%20etc.%29.epub) | not_started |
| DQ-CH04 | [The Appropriate Frame](../../Decision%20Quality/Decision%20Quality%20%28Carl%20Spetzler%2C%20Hannah%20Winter%20etc.%29.epub) | existing_seeds_only |
| DQ-CH05 | [Creative Alternatives](../../Decision%20Quality/Decision%20Quality%20%28Carl%20Spetzler%2C%20Hannah%20Winter%20etc.%29.epub) | existing_seeds_only |
| DQ-CH06 | [Relevant and Reliable Information](../../Decision%20Quality/Decision%20Quality%20%28Carl%20Spetzler%2C%20Hannah%20Winter%20etc.%29.epub) | existing_seeds_only |
| DQ-CH07 | [Clear Values and Tradeoffs](../../Decision%20Quality/Decision%20Quality%20%28Carl%20Spetzler%2C%20Hannah%20Winter%20etc.%29.epub) | existing_seeds_only |
| DQ-CH08 | [Sound Reasoning](../../Decision%20Quality/Decision%20Quality%20%28Carl%20Spetzler%2C%20Hannah%20Winter%20etc.%29.epub) | existing_seeds_only |
| DQ-CH09 | [Commitment to Action](../../Decision%20Quality/Decision%20Quality%20%28Carl%20Spetzler%2C%20Hannah%20Winter%20etc.%29.epub) | not_started |
| DQ-CH10 | [Biases and Traps in Decision Making](../../Decision%20Quality/Decision%20Quality%20%28Carl%20Spetzler%2C%20Hannah%20Winter%20etc.%29.epub) | not_started |
| DQ-CH11 | [Megabiases that Undermine DQ](../../Decision%20Quality/Decision%20Quality%20%28Carl%20Spetzler%2C%20Hannah%20Winter%20etc.%29.epub) | existing_seeds_only |
| DQ-CH12 | [Achieving Quality in Strategic Decisions](../../Decision%20Quality/Decision%20Quality%20%28Carl%20Spetzler%2C%20Hannah%20Winter%20etc.%29.epub) | existing_seeds_only |
| DQ-CH13 | [Achieving Quality in Significant Decisions](../../Decision%20Quality/Decision%20Quality%20%28Carl%20Spetzler%2C%20Hannah%20Winter%20etc.%29.epub) | existing_seeds_only |
| DQ-CH14 | [The Amoco Unleaded Gasoline Decision](../../Decision%20Quality/Decision%20Quality%20%28Carl%20Spetzler%2C%20Hannah%20Winter%20etc.%29.epub) | existing_seeds_only |
| DQ-CH15 | [Building Organizational Decision Quality](../../Decision%20Quality/Decision%20Quality%20%28Carl%20Spetzler%2C%20Hannah%20Winter%20etc.%29.epub) | not_started |
| DQ-CH16 | [Embarking on the DQ Journey](../../Decision%20Quality/Decision%20Quality%20%28Carl%20Spetzler%2C%20Hannah%20Winter%20etc.%29.epub) | not_started |
| DQ-OTHER | [Other local EPUB text, including front/back matter](../../Decision%20Quality/Decision%20Quality%20%28Carl%20Spetzler%2C%20Hannah%20Winter%20etc.%29.epub) | not_started |
| TD4-CH01 | [What is thinking?](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf) | selected_passages_only |
| TD4-CH02 | [The study of thinking](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf) | existing_seeds_only |
| TD4-CH03 | [Rationality](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf) | not_started |
| TD4-CH04 | [Logic](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf) | existing_seeds_only |
| TD4-CH05 | [Normative theory of probability](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf) | existing_seeds_only |
| TD4-CH06 | [Descriptive theory of probability judgment](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf) | not_started |
| TD4-CH07 | [Hypothesis testing](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf) | existing_seeds_only |
| TD4-CH08 | [Judgment of correlation and contingency](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf) | existing_seeds_only |
| TD4-CH09 | [Actively open-minded thinking](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf) | not_started |
| TD4-CH10 | [Normative theory of choice under uncertainty](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf) | not_started |
| TD4-CH11 | [Descriptive theory of choice under uncertainty](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf) | existing_seeds_only |
| TD4-CH12 | [Choice under certainty](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf) | not_started |
| TD4-CH13 | [Utility measurement](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf) | not_started |
| TD4-CH14 | [Decision analysis and values](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf) | existing_seeds_only |
| TD4-CH15 | [Quantitative judgment](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf) | not_started |
| TD4-CH16 | [Moral judgment and choice](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf) | not_started |
| TD4-CH17 | [Fairness and justice](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf) | not_started |
| TD4-CH18 | [Social dilemmas: Cooperation versus defection](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf) | existing_seeds_only |
| TD4-CH19 | [Decisions about the future](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf) | existing_seeds_only |
| TD4-CH20 | [Risk](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf) | existing_seeds_only |
| TD4-OTHER | [Other available pages, including introduction, dividers, references, and indexes](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf) | not_started |
| RWC-CH01 | [Introduction](../../Reasoning%20with%20Concepts/c000400_9780262053419.pdf) | not_started |
| RWC-CH02 | [Conceptual Spaces as a Framework](../../Reasoning%20with%20Concepts/Conceptual%20Spaces%20as%20a%20Framework.pdf) | not_started |
| RWC-CH03 | [Lexical Entailment in Conceptual Spaces](../../Reasoning%20with%20Concepts/c002200_9780262053419.pdf) | selected_passages_only |
| RWC-CH04 | [Induction as Knowledge-What](../../Reasoning%20with%20Concepts/c002600_9780262053419.pdf) | not_started |
| RWC-CH05 | [Reasoning Based on Expectations](../../Reasoning%20with%20Concepts/c003300_9780262053419.pdf) | not_started |
| RWC-CH06 | [Generics](../../Reasoning%20with%20Concepts/c004300_9780262053419.pdf) | existing_seeds_only |
| RWC-CH07 | [Category-Based Induction](../../Reasoning%20with%20Concepts/c005100_9780262053419.pdf) | existing_seeds_only |
| RWC-CH08 | [Analogies](../../Reasoning%20with%20Concepts/c005800_9780262053419.pdf) | existing_seeds_only |
| RWC-CH09 | [Coherence](../../Reasoning%20with%20Concepts/c006800_9780262053419.pdf) | existing_seeds_only |
| RWC-CH10 | [Essences](../../Reasoning%20with%20Concepts/c007400_9780262053419.pdf) | not_started |
| RWC-CH11 | [Conclusion](../../Reasoning%20with%20Concepts/c008200_9780262053419.pdf) | not_started |
| COGNITION-PAPER | [A foundation model to predict and capture human cognition](../../A%20foundation%20model%20to%20predict%20and%20capture%20human%20cognition.pdf) | not_started |
| CO-PAPER | [A Comprehensive Implementation of Conceptual Spaces](../../Concept%20operations/Bechberger-Kuehnberger-2018.pdf) | selected_passages_only |
| DQF-COPY-A | [Fundamentals booklet: uploaded PDF version](../../Decision%20Quality/Decision_Quality_Fundamentals_Booklet.pdf) | not_started |
| DQ-COMPANION | [Decision Quality audiobook companion](../../Decision%20Quality/sources/audiobook-companion.pdf) | not_started |
| DQ-EXCERPT | [Decision Quality chapter 1 publisher excerpt](../../Decision%20Quality/sources/chapter-01-excerpt.pdf) | not_started |
| DQ-GAP | [Closing the Decision Quality Gap](../../Decision%20Quality/sources/closing-the-decision-quality-gap.pdf) | not_started |
| DQF-COPY-B | [Fundamentals booklet: 2009 copy used by existing notes](../../Decision%20Quality/the-fundamentals-of-making-good-decisions.pdf) | existing_seeds_only |
| TD5-EXCERPT01 | [What is thinking?](../../Thinking%20and%20Deciding/sources/chapter-01-publisher.txt) | not_started |
| TD5-EXCERPT02 | [The study of thinking](../../Thinking%20and%20Deciding/sources/chapter-02-publisher.txt) | not_started |
| TD5-EXCERPT03 | [Rationality](../../Thinking%20and%20Deciding/sources/chapter-03-publisher.txt) | not_started |
| TD5-EXCERPT04 | [Logic](../../Thinking%20and%20Deciding/sources/chapter-04-publisher.txt) | not_started |
| TD5-EXCERPT05 | [Normative theory of probability](../../Thinking%20and%20Deciding/sources/chapter-05-publisher.txt) | not_started |
| TD5-EXCERPT06 | [Descriptive theory of probability judgment](../../Thinking%20and%20Deciding/sources/chapter-06-publisher.txt) | not_started |
| TD5-EXCERPT07 | [Hypothesis testing](../../Thinking%20and%20Deciding/sources/chapter-07-publisher.txt) | not_started |
| TD5-EXCERPT08 | [Judgment of correlation and contingency](../../Thinking%20and%20Deciding/sources/chapter-08-publisher.txt) | not_started |
| TD5-EXCERPT09 | [Actively open-minded thinking (AOT)](../../Thinking%20and%20Deciding/sources/chapter-09-publisher.txt) | not_started |
| TD5-EXCERPT10 | [Choice under uncertainty: Normative theory](../../Thinking%20and%20Deciding/sources/chapter-10-publisher.txt) | not_started |
| TD5-EXCERPT11 | [Choice under uncertainty: Descriptive theory](../../Thinking%20and%20Deciding/sources/chapter-11-publisher.txt) | not_started |
| TD5-EXCERPT12 | [Risk](../../Thinking%20and%20Deciding/sources/chapter-12-publisher.txt) | not_started |
| TD5-EXCERPT13 | [Choice under certainty](../../Thinking%20and%20Deciding/sources/chapter-13-publisher.txt) | not_started |
| TD5-EXCERPT14 | [Utility measurement](../../Thinking%20and%20Deciding/sources/chapter-14-publisher.txt) | not_started |
| TD5-EXCERPT15 | [Decision analysis and values](../../Thinking%20and%20Deciding/sources/chapter-15-publisher.txt) | not_started |
| TD5-EXCERPT16 | [Quantitative judgment](../../Thinking%20and%20Deciding/sources/chapter-16-publisher.txt) | not_started |
| TD5-EXCERPT17 | [Moral judgment and choice](../../Thinking%20and%20Deciding/sources/chapter-17-publisher.txt) | not_started |
| TD5-EXCERPT18 | [Fairness and justice](../../Thinking%20and%20Deciding/sources/chapter-18-publisher.txt) | not_started |
| TD5-EXCERPT19 | [Social dilemmas: Cooperation vs. defection](../../Thinking%20and%20Deciding/sources/chapter-19-publisher.txt) | not_started |
| TD5-EXCERPT20 | [Decisions about the future](../../Thinking%20and%20Deciding/sources/chapter-20-publisher.txt) | not_started |

The identical cognition-paper and Baron-PDF checkpoint copies share units with their canonical
files. The two booklet PDFs and different book editions remain separate. Available text outside
the numbered chapters remains in `DQ-OTHER` and `TD4-OTHER`; it has not been silently discarded.

## Remaining work

Complete source reading and requirement discovery, resolve overlap and disputed meanings, and
review the resulting accounts before freezing the acceptance inventories. The immediate continuation
is the rest of DQ chapter 1 and Baron chapter 1, where selected accounts now anchor the work, followed
by the remaining source units. That order is a work sequence, not an exclusion of the other sources.

The current artifact supports inspecting the source boundary, candidate meanings, and later evaluation
obligations. It supplies no new DSL programs, back-translations, runtime traces, compression measures,
or claim of complete coverage. Existing experiments and Foundation v1.0 remain unchanged.
