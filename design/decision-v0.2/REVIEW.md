# Whole-language integration review · 20 September 2026

**Implemented candidate:** [Decision DSL v0.2](../../lib/representation/decision-v0.2/GRAMMAR.md).
The user's requested scope is the whole DSL and existing sample data, preserving the compact
representation/operations notebook format. This is one integration/review round. Old packages,
source files and notebooks remain available; no frozen R01 language has changed in place.

## Required meanings before translation

| Evidence | Required meaning | Prior representation gap | Current representation |
|---|---|---|---|
| Concept v0.2's nine specimens and existing reviews | Quality/domain identity, licensed operations, partial information, dependencies, category attribution and process boundaries | Separate conceptual runtime could not compose into decision content | Same conceptual accounts inside one `decision-model`; all 92 query values, statuses and traces preserved |
| Local SATFIN question snapshot | Three ordered verbal response meanings, source codes and exact question | r10 options had `?` bodies and descriptive identifiers | Interpreted answer values, explicit source codebook, exact question citation |
| All 30 R01 `cases` files | 20 source fields per respondent, raw codes, labels, missing tags/reasons, attribution | JSON alongside the program; no shared operation account for each value | Coded nominal/ordinal or explicitly decoded measurement accounts, attributed observations and profile records |
| All 30 `process-records` files | No supplied personal reasoning or source-grounded resolver | Missing process must not be filled from the profile or answer | `policy unknown`; no computed option, adopted choice or occurrence |
| Existing `P0001-generated.json` and `programs/P0001.rkt` | Authored hypothetical circumstances; unpaid bills before coverage; stop on unknown | Typed predicates inside r10, stopping/selection order in native Racket | Same bounded hypothetical policy expressed in DSL rules and decision-owned `resolve` |
| Broad r10 library | Actions, participants, attitudes, reasons, choices, plans, qualifications, uncertainty and scope | Concept-only demos did not integrate these relationships | Retained fixed content library, now using interpreted qualities and values |

The case/process source files and question snapshot are pinned by the
[migration manifest](../../corpus/decision-v0.2/manifest.json). The migration reads no observed
answers, target file, selection audit, or old notebook outputs containing held-out answers. Its
declared sample scope is 30 survey evidence records, nine concept specimens and four authored
decision controls. It does not claim 30 recovered human processes.

## Grammar-internal findings and repair

| Finding | Classification | Repair and limit |
|---|---|---|
| Nominal unit equality licensed subtraction/comparison without a quality identity | Overbroad | Content delegates to quality-owned contracts; different qualities with identical units are incompatible |
| Positions and changes had one quantity type | Ambiguous | Difference keeps the change role; positions cannot serve as changes |
| Concept operations could not feed a decision | Not compositional | Explicit outer `datum`/`quality` references; policy guards consume conceptual judgments |
| Graded survey options carried their meaning only in names | Undefined / incomplete | `answer` contains an interpreted category; renaming option IDs preserves meaning |
| Resolution order was external host-language control | Not compositional | Attributed, ordered first-match policy; unknown guards stop rather than fall through |
| Numeric source codes could be mistaken for magnitudes | Overbroad | Partial source codebooks distinguish category order from explicit measurement decoding |
| A heterogeneous profile might be presented as an integral domain | Overbroad | A record owns attributed field views; a domain still governs actual joint constraints |

The simplest alternative is keeping JSON plus a native Racket conditional. It can reproduce the
existing hypothetical output, but leaves data interpretation, permissible operations, option
meanings and control order split across unrelated conventions. The integration makes these
relationships inspectable under one fixed language. It adds one generic source-code interpretation
mechanism and one bounded resolver account, not one operator per survey field or example.

The resolution account remains provisional. One authored SATFIN hypothesis and theoretical controls
justify exercising its contract, not a claim that ordered rules describe most human decisions.
No scoring, preference aggregation, probabilistic resolver or learned policy is silently supplied.
The qualitative content library describes substantially more than its evaluable truth fragment.

## Source-profile pilots and full application

Five source profiles were checked before writing the complete new sample set:

| Pilot | Distinguishing source evidence | Preserved boundary |
|---|---|---|
| P0000 | Household work status and survey-inapplicable work-hour fields | Missing tags remain unknown information, not zeros or inferred domain applicability |
| P0001 | Known income bracket and recorded working hours | Bracket order differs from measurement arithmetic; no policy is inferred |
| P0009 | Top-coded young-child count | “2 or more” remains an ordinal category, never exactly two children |
| P0017 | Missing age and skipped income | Both reasons survive; neither becomes an answer or a resolver parameter |
| P0034 | “Don't know” income | Unknown income stays distinct from a known low bracket |

The same grammar then represents all 30 profiles. The source audit checks every one of 600 fields,
not just these pilots: field identity, all original metadata, unknown/known status, interpreted
category versus magnitude, and units. It also checks exact question identity/wording, complete
offered answer meanings and unresolved resolution. Reported numeric labels for age, children,
adults and work hours are explicitly mapped to measurements. Education/top-coded age-group counts
and income remain ordered categories. Other nominal categories receive equality without invented
order. Each partial codebook is shared across cases; its entries do not claim to cover unobserved
survey codes. New censored or nonnumeric labels in a measured field stop regeneration for review.

This is source-record migration, not admission of a complete natural decision corpus. The pilots
cannot supply absent reasoning. Structural inspection in fresh Racket processes and same-author
source comparison were performed; a fresh independent semantic reader was **not** commissioned.
Full-decision acceptance, independent review and generality assessment remain open. No population
prediction or parameter fitting was performed.

## Semantic challenges

- **Operand audit:** coverage names both domains and qualities, and a reference quantity.
  Guards receive a membership/equality judgment and an explicit choice target. Directives expose
  speaker, actor and action operands. Offered responses expose their quality and value. No runtime
  operation parses suggestive identifiers or prose for hidden instructions.
- **Identifier renaming:** neutralizing subject, domain, quality, relation, binding, decision and
  option identifiers preserves the SATFIN assessments and the selected response meaning. The
  selected ID changes with its binding; “more or less” remains the actual typed answer value.
- **Executable relation query:** the action control retrieves the command's source, recipient and
  full visit relation. Its believed occurrence is absent from the outer occurrence query. The
  existing implementation commitment prescribes an action without asserting execution.
- **Discriminating substitution:** command becomes request and disappears from command retrieval;
  an inconsistent addressee/action agent is rejected. Four months of reserves changes the
  hypothetical middle answer to high; unpaid bills selects low before consulting coverage.
- **Near misses:** a shared unit does not permit cross-quality arithmetic; a position is not a
  difference; income category codes cannot be divided; an unknown early guard cannot select an
  otherwise branch; a failed operation is not a false proposition.
- **Recoding and unit invariance:** changing a source age code from 68 to 68000 while keeping its
  explicit magnitude mapping preserves arithmetic. Two months and one sixth of a year give the
  same policy outcome. Equivalent quantity units identify the same distribution state and cannot
  be duplicated inside closed support.

## Notebook review

The [current index](../../learning/notebooks/decision-dsl/decision-v0.2/README.md) contains 13 compact
notebooks. The nine concept lessons preserve their previous representations and selected operations,
changing only the whole-model header/runner. Their existing source reviews remain applicable and
their full specimen regressions pass; this does not add new independent review evidence.

| New notebook | Program reading and source comparison | Interpretation limit |
|---|---|---|
| 10 · Survey profile | Two-field P0001 excerpt: known income and unavailable adult count; meaningful alternatives; unknown policy | The notebook labels its excerpt. The full corpus retains all 20 fields for every person |
| 11 · SATFIN policy | Same existing hypothetical bills/reserves/interruption account and ordered branching; source attribution survives views | No actual reasoning or adopted response is claimed |
| 12 · Action scope | Command roles, belief nesting and committed response remain recoverable from structure | Authored control; no claim of a real directive or event |
| 13 · Typed uncertainty | Same-quality arithmetic, affine changes, exhaustive finite probability support and equivalent units compose | Authored measurements/masses; they do not provide a behavioral policy |

Each notebook has six cells and only the essential description, representation and operations.
The notebook helper transports DSL and displays returned values; all semantic operations execute
in Racket. Operations append to the live representation cell, not a reloaded disk specimen.
Dependency hashes include the whole runtime, reused conceptual accounts, source records and
applicable source reviews. Source/fidelity reviews live here rather than expanding the notebooks.
The SolveIt kernel is used offline; no live model/backend behavior is claimed.

## Validation and remaining limits

- 14 whole-language test groups plus the 16 existing concept groups pass.
- All nine full concept specimens preserve 92 prior query results and full traces.
- All 30 survey models execute and their 600 fields pass exact metadata and interpreted-value
  comparison against the original sources. Their offered answers and question wording also match.
- Thirteen notebooks execute in fresh SolveIt kernels, with 39 code cells and no cell errors.
- Historical r10 and concept packages remain unchanged. Their own notebook snapshots remain pinned.

These checks establish executable behavior and the stated source-record preservation. They do not
establish that a conceptual geometry is psychologically valid, an authored rule is a person's actual
reasoning, the fixed action library covers every decision domain, or the survey supports a predictive
population model. Those require additional sources and independent semantic assessment.
