# Three-book foundation research log

**Current source status:** all 47 numbered chapter bodies in the three working books are available locally. The [upload update](#user-upload-update) records the complete Baron fourth edition; the [EPUB correction](#dq-epub-correction) records the complete 2016 DQ book that the earlier file review missed. The DQ fundamentals PDFs remain separate supplements. Earlier entries below are historical research records, superseded where they describe missing source access; they are not current acquisition or reading claims.

Date: September 22, 2026. Scope: identify the three books, locate accessible primary material, provide an entry for every numbered chapter, and explain their relationship to Decision DSL. “Find everything” was bounded to book identity, chapter structure, available book sources and supporting author/publisher material. This is not a claim to exhaust all reviews, editions, translations, or cited literature.

Workflow: [literature-research skill](/home/norman/.codex/skills/literature-research/SKILL.md). The user's reference directory was used; no new DSL or runtime changes were made for this task.

## Discovery and edition selection

- Searched the existing project reference archive and relevant PDF/EPUB filenames with `rg`. Found eleven complete *Reasoning with Concepts* chapter PDFs and an earlier critical review. No local *Decision Quality* or *Thinking and Deciding* book files were found in the inspected project locations.
- Verified *Decision Quality* against Wiley's book record and chapter list: Spetzler, Winter, Meyer; 2016; sixteen numbered chapters.
- Verified *Thinking and Deciding* against Cambridge's fifth-edition record and chapter pages: Baron; twenty numbered chapters. Used the current edition because the user did not name an edition and no local copy established one. Recorded the 2023 catalog / 2024 frontmatter discrepancy explicitly.
- Verified *Reasoning with Concepts* against MIT Press: Gärdenfors and Osta-Vélez; May 26, 2026; eleven numbered chapters. Reused existing files without replacing the earlier review or its source manifest.

Representative web searches included title/author/publisher queries; chapter DOI searches for Wiley; fifth-edition ISBN and excerpt queries for Cambridge; and searches for author-hosted or authorized public previews. Primary publisher content was preferred to summaries by third parties.

## Found, acquired, and read

| Material | Found | Acquired locally | Used in reading |
|---|---|---|---|
| *Reasoning with Concepts*, chapters 1–11 | Existing local archive | Reused all 11 PDFs | Substantive sections and conclusions for every chapter; prior detailed review consulted |
| MIT Press book record | Official publisher site | URL recorded | Bibliographic identity, date, and open-access status |
| *Decision Quality*, chapter 1 | Wiley excerpt link discovered through a bookseller's sample link | Publisher PDF, 8 PDF pages, including a final blank page | Chapter text, conclusion, and endnotes, printed pp. 3–9; final blank page corresponds to p. 10 |
| *Decision Quality*, audiobook companion | Gildan Media companion PDF | PDF archived | Selected chapter pages; not full chapters or the complete book |
| *Decision Quality*, chapter summaries | Wiley chapter records | URLs recorded in manifest | Fourteen summaries, with chapter 10 covered by companion/preview and chapter 11 by licensed preview |
| *Decision Quality*, chapters 10–11 licensed previews | O'Reilly book preview pages | URLs recorded | Opening and section list; later chapter text unavailable |
| *Closing the Decision Quality Gap* | Authors' essay hosted by SDG | PDF archived | Framework and distinction between decision quality and outcome; supplemental, not counted as full chapter access |
| *Thinking and Deciding*, chapters 1–20 | Cambridge fifth-edition pages | Twenty text snapshots, each retaining source URL and date | All public opening paragraphs, which the site calls summaries |
| *Thinking and Deciding*, frontmatter and contents | Official Cambridge asset URLs | Not acquired; download connection timeouts | Selected indexed metadata and section headings read through web search |
| *Thinking and Deciding*, chapter 1 excerpt | Official Cambridge asset URL | Not acquired; direct web open failed | Indexed opening used for the introductory description of rational thinking |

The precise file sizes and SHA-256 values are in each book's `SOURCES.json`. Text snapshots contain the publicly displayed chapter openings, not reconstructed chapter bodies. Downloaded PDFs were checked for a PDF header and parsed with `pdftotext`; this establishes format/readability, not truth of their claims.

## Access gaps and exclusions

Cambridge's full chapters required access not available in this session. The author institutional homepage returned HTTP 403. Two identified authorized retail-preview alternatives, Kobo and ebooks.com, also returned HTTP 403 to direct requests. Cambridge's supporting-material listing was readable, but its slide download required registered instructor access and was not acquired. No authentication, payment, or access restriction was bypassed.

Wiley access varied by URL and tool; official indexed summaries remained available for most chapters. The full book was not acquired. The publisher-hosted sample and audiobook companion were sufficient for stronger coverage of selected material, but chapter 11 remains limited to its opening and section list. URLs whose `/pdf/` route exposed only a summary were not labeled as acquired chapter PDFs.

MIT Direct returned HTTP 403 when checking for additional material. The already available chapter PDFs provided all main-text chapters; separate front/back matter was not acquired. Existing mathematical criticisms were preserved rather than converted into settled facts about the theory.

Excluded from the evidence base: generic commercial or generated book summaries, student notes whose edition or chapter coverage did not match, an incorrectly dated third-party fifth-edition upload, unrelated books with similar chapter titles, and unauthorized full-text download offers. Earlier editions of Baron's book were not silently mixed into the fifth-edition chapter sequence. Search discovery of a source did not count as acquiring or reading it.

## Synthesis choices

The RWC guide summarizes the authors' proposals from available full chapters while labeling project implications and reviewer cautions. The DQ guide labels partial and summary-only coverage per chapter. The Baron guide is explicitly provisional: it separates verified chapter focus from original educational explanation and does not attribute inaccessible empirical details to the book.

Every chapter has a short check with a suggested answer. These checks are original educational aids; they are not quotations of exercises from the books. The cross-book comparison separates concepts, inference, decision evaluation, and implementation commitment. It does not claim that the books jointly specify a particular grammar.

## Verification

Checked all 47 numbered entries against the publisher chapter lists or existing full-chapter source records, checked their source-manifest entries and local source hashes, and checked 115 local documentation links and explicit chapter anchors. The new archive includes three DQ PDFs (8, 38, and 24 PDF pages) and twenty Cambridge chapter-opening snapshots, in addition to the eleven reused RWC PDFs. Existing sources and prior reviews were retained. No experiment replication or DSL implementation testing is claimed by this documentation task.

To upgrade coverage, the missing input is a licensed fifth-edition copy of *Thinking and Deciding* and the remaining full chapters of *Decision Quality*. The current archive remains useful and inspectable without presenting these access gaps as completed full-text reading.

## Scope clarification: summaries support the DSL boundary

Later on September 22, the user clarified that the books are intended to define the project's
coverage target: represent the main framework first, then most of the books' concepts and problems.
The user will supply the remaining PDFs. The [DSL coverage checklist](DSL-COVERAGE-CHECKLIST.md)
now records 26 candidate framework families and distinguishes specified semantics, demonstrated
representation, and implemented computation. The [problem register](BOOK-PROBLEMS.md) records 13
previously located examples as discovery seeds, without treating them as evaluated cases.

The theory-coverage-quality skill informed the evidence boundaries and review judgments. This work
prepared the scope and review contract; it did not perform a frozen-framework coverage audit or
change grammar definitions. Project goal documents now place book-based framework coverage before
survey simulation. Checked the 26 family IDs, 13 seed IDs, and 85 local links in the affected scope
documents; no missing targets were found. No coverage score or new implementation result is claimed.

<a id="user-upload-update"></a>

## User-upload update

Later on September 22, the user supplied three PDFs in the book directories:

| File | Identity established from the document | Treatment |
|---|---|---|
| `Thinking and Deciding/thinking-and-deciding-fourth-edition.pdf` | Jonathan Baron, fourth edition; copyright 2008, first print publication 2007; 600 PDF pages | Adopted as the working edition; all 20 numbered chapters available |
| `Decision Quality/the-fundamentals-of-making-good-decisions.pdf` | Keelin, Schoemaker, and Spetzler; Decision Education Foundation; 2009 cover and interior; 24 PDF pages | Principal supplementary booklet for framework reading |
| `Decision Quality/Decision_Quality_Fundamentals_Booklet.pdf` | Same booklet title and authors; 2019 cover with 2009 interior copyright; 24 PDF pages | Alternate layout/version, checked on selected passages; not counted as independent theoretical evidence or a second set of cases |

All three were identified with `pdfinfo`, hashed with SHA-256, and extracted with `pdftotext -layout`. The manifests preserve upload provenance without inventing download URLs. PDF creation/modification timestamps were not treated as publication dates. Baron's main-text page mapping is printed page + 16; the booklet mapping is printed page + 1. No replacement downloads were needed.

**Reading scope:** for Baron, read the contents, up to the first 4,800 characters of each chapter's opening two pages, and all conclusion sections, including adjacent answers where present. Additional substantive passages were read on search and inference, logical testing, probability calibration and Bayes updating, artificial concept learning, information value, prospect theory, multiattribute utility, and discounting. Exact spans are in the new manifest. This supports a high-level chapter guide and framework requirements, not a claim of exhaustive reading of the 600-page file or a complete experiment inventory.

The 2009 booklet's contents and printed pp. 2–22 were read. The 2019-cover version's selected passages were compared, including its appraisal prompts and authority roles. The 2009 group-process figure on printed p. 21 was rendered and visually checked to preserve the separate decision-maker and working-team roles. The two documents share their main framework; they have layout and presentation differences and were not declared identical. Their personality-style example was recorded as an attributed source claim, not promoted into a mandatory project ontology.

**Resulting artifacts:** replaced the active [Baron chapter guide](<Thinking and Deciding/CHAPTER-SUMMARIES.md>) with fourth-edition summaries, retaining the [fifth-edition preview guide](<Thinking and Deciding/CHAPTER-SUMMARIES-5E-PREVIEW.md>) and manifest separately. Added [booklet section notes](<Decision Quality/FUNDAMENTALS-NOTES.md>) and [draft operation contracts](FRAMEWORK-OPERATIONS.md). Updated all eight Baron framework families with fourth-edition page references, and separately marked booklet support for the eight DQ families. The 2016 DQ chapter-availability records were not upgraded by substituting the booklet.

The [problem register](BOOK-PROBLEMS.md) now contains 22 main-book discovery seeds and three separately identified supplementary examples. TD-P01–TD-P03 were verified in the fourth edition and retain their identities with corrected locations. Nine additional Baron examples were located; they are not translated cases or successful coverage results. The 26 framework families retain their IDs and unchecked review status. The literature-research and theory-coverage-quality workflows inform these evidence boundaries; no frozen DSL coverage audit, grammar change, or experiment replication was performed.

**Verification:** all 47 current chapter titles match their source-manifest records, all 26 framework IDs and 25 seed IDs are unique, the archived and current source hashes agree with local files, and 181 local links/anchors across the ten checked guides, scope documents, and this log resolve. Edition navigation, PDF page mappings, and whitespace were checked separately. Remaining work is semantic review and complete concept/problem extraction; the remaining source gap is principally the full 2016 DQ book, not the supplied Baron fourth edition.

<a id="dq-epub-correction"></a>

## Decision Quality EPUB correction

Later on September 22, the user pointed out that the EPUB in the Decision Quality directory is the book. The earlier upload review had inspected the PDFs and missed it. The [file](<Decision Quality/Decision Quality (Carl Spetzler, Hannah Winter etc.).epub>) is the complete *Decision Quality: Value Creation from Better Business Decisions* by Carl Spetzler, Hannah Winter, and Jennifer Meyer, Wiley, copyright 2016. This corrects the preceding access-gap claim; it does not imply that the user needed to supply another copy.

Verified the title and copyright pages, EPUB ZIP contents, OPF metadata and spine, and NCX navigation. All 16 chapter members are present and text-readable. Recorded the file size and SHA-256 in the [manifest](<Decision Quality/SOURCES.json>). Its package date is February 15, 2016, while the previously recorded Wiley online publication date is March 7; both identify the 2016 book. No edition change follows from that discrepancy or from Calibre metadata timestamps. The reflowable EPUB has no print-page map, so new locators use chapter, named section, internal member, and anchor.

**Reading scope:** chapter openings and syntheses where present; substantive sections on framing, alternatives, information, values, reasoning, commitment, biases, process, and organizational adoption. Read the house and office examples, linked Michael sections, Robin's full case, the Amoco narrative, the oil-sands process example, and all five megabias discussions. Some broader sections were sampled; precise reading limits are recorded per chapter. Inspected embedded figures 4.2, 5.2, 8.3, 13.3–13.5, and 14.6 because text extraction omits their graphical structure and numbers. This supports framework-level chapter summaries, not an exhaustive reading or validation of every empirical claim.

**Changes to the framework evidence:** all D families now have full-chapter source availability. D04 distinguishes preference-equivalent values, time discounting, and risk treatment. D05 distinguishes chance aggregation from action choice. D07 now has direct chapter evidence for all five megabiases and the distinction between confidence, consensus, approval, and quality. The operation document gives corresponding draft contracts without changing the grammar or declaring semantic coverage.

The first five DQ problem seeds now point to the full EPUB; two further seeds cover the printer comfort-zone example and the oil-sands dialogue process. The register has 24 main-book seeds and three supplementary booklet seeds. It preserves subjective probability revisions, contingent follow-up choices, authorization, and projected versus realized outcomes. Complete source access does not mean every narrative supplies a fully reproducible numerical model. The 26 framework families remain unchecked pending semantic review against a frozen framework; case extraction and DSL translation remain later work.

**Verification:** all 47 guide headings match their chapter records; all 16 DQ chapter members also match the EPUB navigation and occur in its spine. Checked 18 source hashes and sizes, 192 EPUB member/anchor references, 188 local documentation links and anchors, 26 unique unchecked family IDs, and 27 unique seed IDs. These checks passed, as did whitespace checks on the ten reviewed Markdown files. Historical access-gap entries above are explicitly superseded; current reference documents identify the complete EPUB. No DSL implementation result or coverage percentage is claimed.

## Chapter notebook coverage review

On September 22 the user requested DSL programs in notebooks for every chapter, to expose coverage, gaps, and performance. Created [47 notebooks](../notebooks/decision-dsl/theory-coverage/README.md): 16 for DQ, 20 for the Baron fourth edition, and 11 for RWC. The fixed review baseline is the existing implemented decision-v0.2 package, its concept accounts, fixed content library and runner. Exact runtime and source digests are in [FROZEN-BASELINE.json](../notebooks/decision-dsl/theory-coverage/FROZEN-BASELINE.json). The language was not changed during review.

Applied the [learning-notebook skill](/home/norman/.codex/skills/learning-notebook/SKILL.md) and [theory-coverage-quality skill](/home/norman/.codex/skills/theory-coverage-quality/SKILL.md). Revisited original chapter syntheses and selected passages, including DQ's operation and case sections, Baron's birth-order, elective, card, mammography, test-value, computer, height/weight and risk examples, and RWC's domain, expectation, generic, induction, analogy and covariance discussions. The recorded locators define each probe's source boundary. These readings and the earlier chapter guides support the stated challenges, not exhaustive extraction of every concept or problem.

The review contains 104 individually stated requirements, with 27 authored theoretical controls and 20 book-example fragments. All 26 initial framework families have evidence links. Every notebook embeds its source account, complete attempted program, actual results, a meaningful counterfactual, worked feedback, simpler alternative, and Codex's completed same-author comparison with the source. Query success is separate from semantic adequacy. Source-supplied relationships lost by a program are distinguished from unavailable facts. No complete book-case admission, independent review, human prediction result or whole-book coverage percentage is claimed.

All 47 notebooks ran in fresh SolveIt kernels: 255 code cells and 94 DSL invocations. Saved outputs retain deliberate unsupported operations, role/scale errors and four rejected malformed counterfactuals. Verification checked runtime/source digests, notebook/output integrity, 362 local links, and independent arithmetic and semantic controls, including unknown-stops behavior, nested belief versus occurrence, Michael/Amoco arithmetic, circular distance, region inclusion and default specificity. SolveIt registration, empty prompt safety, live preceding-cell context and refusal without context were checked with a mocked backend; no live model call was used. [VALIDATION.json](../notebooks/decision-dsl/theory-coverage/VALIDATION.json) records the checks.

The [coverage report](CHAPTER-COVERAGE-REPORT.md) and [chapter matrix](../notebooks/decision-dsl/theory-coverage/CHAPTER-MATRIX.md) identify the next semantic questions. Working typed quantities, scope and bounded operations coexist with major gaps in frames/processes, composed strategies, probability/value transformations, collective decisions, analogy and conceptual learning. Accepted but inadequate specimens include an over-budget allocation, an out-of-range ratio-valued probability, and a relation-breaking analogy record. These are evidence for design review, not silently patched grammar changes. The broad framework checklist remains unfinished.
