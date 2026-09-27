# Design review of the search notebooks

2026-09-25 · input to [design draft 0.1](PROPOSAL.md).

The requested `search-2.4/` examples are located at
[`learning/notebooks/decision-dsl/search-v2.4/`](../../learning/notebooks/decision-dsl/search-v2.4/README.md).
Reviewed the three notebooks' source cells, explanations and saved text outputs, their shared
illustrative library, and the reference sketch where it defines a design choice. No notebook or
reference engine was run, edited, regenerated or repaired. This is a review of the represented
reasoning, not an implementation audit or a new evaluation result.

Inputs were read from repository checkpoint `bd74adf` (`Adopt Foundation v2.4: search under
uncertainty, with worked notebooks`). Cell numbers below are zero-based indices in the notebook
JSON. All example figures and rules are illustrative; the notebooks say their everyday library
has not been extracted from the three books.

## What the samples establish as design examples

| Notebook | Saved base result | Distinction worth retaining |
|---|---|---|
| [Cheap car](../../learning/notebooks/decision-dsl/search-v2.4/01_cheap_car.ipynb) | 2 attempts; both reach the compact | A contextual meaning, a seating requirement, and a running-cost preference have different jobs |
| [Safe phone](../../learning/notebooks/decision-dsl/search-v2.4/02_safe_phone.ipynb) | 6 attempts; 2 reach the iPhone | An attributed reason can conflict with a soft price concern; alternative existing tradeoff rules yield different paths |
| [Leaving a job](../../learning/notebooks/decision-dsl/search-v2.4/03_leave_job.ipynb) | 3 attempts; 2 reach X | Affordability can constrain a preference for growth; a reference change can alter the result |

These counts report saved outputs, not results reproduced in this review. The examples share
useful elements: explicit source labels, supplied alternatives, library-based meanings, paths
that expose intermediate assessments, and revisions that make dependence on information visible.

## Cheap car: facts, requirements and preferences

**Cells 4, 15, 19–22, 24–32.** Unlike the short foundation example, the notebook explicitly supplies
a household size of four. This resolves that example's missing fact. The library also supplies
an ordering of running costs, making its preference more specific than “running cost matters.”

The daily commute is attributed to “said: to get to work,” which does not establish frequency.
The design should retain it as an illustrative stipulation or require additional evidence, rather
than treating the phrase as a complete source for that fact.

The group reference ($14,000) and population reference ($20,000) both lead to the compact. Adding
a personal budget of $10,000 creates a third successful attempt. This shows different bindings of
one meaning. It does not show what happens when a more general reading conflicts with an explicit
personal hard cap. The first design needs a rule for that conflict independently of search order.

The SUV fails the price assessment under both original readings. The minivan passes the
requirements but loses under the running-cost preference. Those failures are substantively
different. The latter is conditional on the notebook's mandatory use of eligible preferences;
it cannot be generalized to every possible composition in a larger library.

“Low monthly payments,” “a large trade-in,” and “we carpool” are suggested avenues for obtaining
new evidence or developing another library version. An unsuccessful search does not establish
any of them as the missing explanation.

**Design consequence:** separate supplied facts, meaning bindings, mandatory requirements,
optional preference hypotheses, and evidence requests. The same result under several references
does not establish that those references are interchangeable.

## Safe phone: reason scope and the cost of a shorter path

**Cells 4, 15, 19–22, 24–26.** The notebook preserves the stated support for the iPhone and contrasts
two tradeoff rules. It deliberately does not transfer Ana's stated reason to the cheaper flagship.
This is a useful example of attribution and scope.

However, the engine's operative distinction is whether an option has *any* stated reason. The
content “it's safe” is retained as explanatory text; it is not used to derive what safety means or
to compare the phones' safety. The example therefore demonstrates scoped reason use, not a
general representation of safety reasoning. The first design should preserve that boundary and
allow a reason's content to participate when an applicable conceptual rule is supplied.

The table reports both statements “honored” even when the iPhone exceeds the price reference and
is retained by a tradeoff. That can mean both concerns were considered, but it cannot mean both
were satisfied. The design must distinguish satisfied, violated, outweighed and unresolved roles.

The later $1,100 purchase is a historical price. The library explicitly permits it as a reference,
so the sketch can construct the shorter path it displays. The unresolved design issue is the
applicability of that relation: a past expenditure does not automatically express a current limit
or unchanged willingness to spend. “More personal” and “shorter” do not settle that issue.

The two opposite tradeoff rules make the search productive, but also expose a library-quality
question. The library's source description mentions a “strong reason”; the sketch uses the
presence of a reason without a separate account of strength. A fixed library can still be too
permissive. Definitions and conditions must do more work than the rule's suggestive name.

**Design consequence:** retain the content and scope of reasons, make conflict resolution a
selected rule, and assess reference applicability before rewarding specificity or economy.

## Leaving a job: a concern is not yet a dominant priority

**Cells 4, 15, 19–22, 24–27.** The notebook makes the hard/soft distinction concrete: a 30% pay cut
is excluded under every supplied reference, regardless of growth.

Two interpretations are already embedded in its inputs:

- “Growth matters” becomes a priority that ranks higher growth first. The text establishes a
  concern, while the stronger ordering is a candidate rule use unless separately stated.
- “Expenses are 85% of take-home pay” becomes an affordable cut of 15%. The remainder can be
  calculated, but interpreting it as an affordability limit needs assumptions about obligations,
  reserves and the applicable income basis. No such financial rule is represented in the notebook.

The group fact measures typical accepted pay cuts among people changing jobs for growth. That
describes behavior. Applying it to individual affordability needs a declared relation; it is not
automatically the same quality as a personal financial limit.

**Design consequence:** retain operations with their meanings, distinguish concern from priority,
and keep group behavior separate from personal capacity. The walkthrough can use 15% as an
explicitly stipulated input while recording the missing derivation.

## Shared design choices that the sketch currently fixes

The [library](../../learning/notebooks/decision-dsl/search-v2.4/library-everyday-v0.dsl) and
[reference sketch](../../learning/notebooks/decision-dsl/search-v2.4/search-sketch.rkt) make the
following choices. They are useful prototype decisions, not necessarily the general design.

| Choice | What is present | Proposed treatment in the first design |
|---|---|---|
| Search dimensions | Reference bindings and, on a conflict, alternative tradeoff rules | Also make rule selection and admissible composition explicit design choices |
| Applicable rules | All eligible requirement and preference rules are applied | Preserve mandatory requirements; distinguish eligibility from optional hypothesized use |
| Preference order | Earlier library entries dominate later ones through lexicographic ranking | An ordering needs semantic justification or an explicitly available composition rule |
| References | Available person, group and population references are tried in that order | Check eligibility and hard constraints separately from preferred search order |
| Successful path | The observed choice belongs to the final top set, including ties | Distinguish a derived selection from membership in an unresolved set |
| Soft concern | Applied as a filter unless a named tradeoff retains a supported option | Represent opposition explicitly; use an existing rule to resolve it |
| Groups | Supplied descriptions and `defined-by` links | Make membership and reference relevance separate assertions |
| Quality | Counts of statements, facts and rules and reference levels | Inspect meaning and dependencies; raw counts are diagnostic rather than validity evidence |

The quality helper counts every non-`reason-for` statement as “honored,” so the displayed coverage
number is not an independent check of whether each condition was satisfied. Likewise, “first
path” reports search order. It is not a comparison establishing that the path is best across all
of v2.4's quality dimensions.

The examples' narrow range should remain explicit: one actor, supplied options, supplied groups,
one vague price or pay-cut comparison per case, and an authored library. The design should allow
qualitative concepts, partial knowledge and several interacting concerns, but these samples do
not yet demonstrate them or show extraction from unstructured evidence.

## Earlier design documents: retain, revise, defer

| Document | Retain for the first design | What does not carry over as an immediate requirement |
|---|---|---|
| [Concept model](../../CONCEPT-MODEL.md) | Dimensions, supported domains, contextual properties, attributed partial descriptions; membership and preference are different | Mandatory geometric treatment of every vague concept |
| [Operational concept proposal](../concepts-v0.2/PROPOSAL.md) | Meanings determine legitimate operations; derived results preserve scope, uncertainty and dependencies | A decision about interfaces, modules or runtime mechanisms |
| [Earlier root design](../../DESIGN.md), retained v2.2 account | Evidence versus hypotheses, bounded library composition, meaningful forward consequences, readable reconstruction | A mandatory repeated-trial experiment and held-out-prediction gate |
| [Rule-source requirement](../foundation/v2.2/RULE-SOURCES.md) | Existing definitions and preferences; authorized bindings; library development separate from case search | Its historical evaluation contract where superseded by v2.3/v2.4 |
| [Perspectives review](../../PERSPECTIVES-REVIEW.md) | Compression, internal reuse, uncertainty, process visibility; different claims need different evidence | Universal coverage and community interchange as present milestones |
| [Research strategy](../../RESEARCH-STRATEGY.md) | Start from concrete accounts; do not hide semantics in private operators or names | The historical experiment plan and architecture as settled decisions |
| [Evaluation pilot](../evaluation-pilot/v0.1/PILOT-REPORT.md) | A correct answer can depend on the wrong premise; free-text names do not establish operational meaning | Its measured results as evidence about the new search design |
| [Foundation v2.4](../../FOUNDATION-v2.4.md) and [review](../foundation/v2.4/REVIEW.md) | Search existing information and rules; choice match followed by quality assessment; multiple plausible paths | Runtime-gap repair as the task of this design round |

The operational proposal already supports partial meanings and qualitative operations; the new
search design should compose those accounts rather than reducing every concept to a number.
The notebooks' reference lookups are one search pattern within that broader design.

## Recommendation

Use these examples to define the explanation's parts and the permitted hypotheses before choosing
syntax. The first draft should state which information is supplied, how its meaning licenses a
rule, what may be selected during search, what makes the resulting path valid, and what remains
unresolved. These are the commitments in [the proposal](PROPOSAL.md).

The root `README.md` and `EVALUATION.md` still advertise v2.2 priorities. This review records that
alignment debt; it does not use those older priorities to override v2.4 or revise historical
experiments. The root `DESIGN.md` now points to this draft and labels its previous account historical.
