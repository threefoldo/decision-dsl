# Literature inventory v0.5 — chapter 4 of DQ and Baron

This draft adds full reading and candidate discovery for **Decision Quality chapter 4,
“The Appropriate Frame,” and Thinking and Deciding (4e) chapter 4, “Logic.”** It adds
**21 concept candidates and 49 problem records**, bringing the cumulative totals to
**135 concept candidates and 212 problem records**. Two existing seeds—the house decision and
four-card task—are expanded under their original IDs.

Across the foundation books, **8 of 47 chapters now have full reading and inventory drafts;
39 still need that pass**. Completeness and independent admission remain pending for all eight.
This is inventory progress, not a new DSL coverage or execution result.

The scope remains [Foundation v1.0](../../../../FOUNDATION-v1.0.md) and the unchanged
[local-literature-v1 source set](../../LOCAL-LITERATURE-v1.json). The
[previous draft](../v0.4/INVENTORY.md), earlier inventories, experiments and notebooks remain unchanged.

## What this pass adds

DQ chapter 4 turns framing into explicit operations: clarify purpose, expose assumptions,
compare stakeholder perspectives, set scope, classify decisions as given/current/deferred, and
revise the frame when new evidence changes the question. Its house example grows from a $2,000
painting-and-carpeting project into retirement planning before being bounded to a joint living
situation decision for the next 5–10 years. The agreed three-month decision deadline and a desirable
10-mile location range have different meanings from that living horizon. No final house or move
is chosen in the text. See DQ-P01 in the [problem records](PROBLEMS.json), grounded in
[the DQ EPUB](<../../Decision Quality/Decision Quality (Carl Spetzler, Hannah Winter etc.).epub>),
member `index_split_012.html`, “An Extended Example: The House Decision” through Figure 4.2.

The **decision hierarchy contains choices, not every fact or desired outcome**. A future profitable
house sale cannot be treated as a settled decision. The source itself leaves an ambiguity: its
figure lists affordability as given while the prose restricts the hierarchy to controllable
decisions actually made. The inventory preserves both statements rather than inventing an earlier
budget commitment to reconcile them. See DQ-C042–043 and source issue `SRC-DQ-CH04-01`.

The Friday-afternoon example also demonstrates **a framing conclusion without a final action**.
The original stay-late-or-leave question becomes who can finish the work and when while respecting
both professional and personal commitments. Saturday work is proposed, not agreed or executed.
Likewise, the capacity-crunch story reaches a new frame after finding that about one-third of
products lose money; it supplies neither a final capital budget nor an observed profit increase.
These distinctions matter when deciding what a later executable representation must reproduce
(DQ-P40 and DQ-P45).

Baron chapter 4 distinguishes **valid inference, accepting a task’s premises, and selecting tests**.
A conclusion can follow from hypothetical premises without those premises being known facts.
A participant may reject the hypothetical task rather than fail its inference rule. In the
four-card task, selecting A and 7 identifies necessary observations; it does not supply the hidden
faces or establish whether the rule is true. These are different outputs and need different checks.
See TD4-C067–077 and TD-P05 in the [concept](CONCEPTS.json) and [problem](PROBLEMS.json) records,
grounded in the [Baron PDF](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf),
printed pp. 77–93 (PDF pp. 93–109).

The chapter then reaches **qualified argument rather than deduction alone**. Toulmin’s datum,
claim, warrant, backing, qualifier and rebuttal separate a conclusion from why the evidence supports
it and when that support fails. Historical observations can warrant a weaker present-tense claim.
The same datum can also have opposite evaluative roles under different goals. The later Cadillac
example reuses the existing heavy-car case, TD-P16, with an additional source reference instead of
being counted as an independent new problem. See TD4-C078–080 and printed pp. 94–97.

These formal examples provide precise contrasts, but they do not reduce the project’s target to
formal deduction. The chapter explicitly limits logic to part of inference; evidence search,
uncertain warrants, changing frames and competing possibilities remain necessary in the inventory.

## Progress

| Foundation book | Chapters | Full reading and draft | Still needing a full pass |
|---|---:|---:|---:|
| Decision Quality | 16 | 4 | 12 |
| Thinking and Deciding, 4e | 20 | 4 | 16 |
| Reasoning with Concepts | 11 | 0 | 11 |
| **Total** | **47** | **8** | **39** |

RWC chapter 3 has selected passages checked and remains among the unfinished chapters. The older
47 chapter notebooks remain illustrative probes, not completed inventory or acceptance reviews.

The complete local boundary still has 42 source paths, 40 distinct byte contents and 76 reading
units: eight fully read with drafts pending review, two with selected passages checked, 21 with
seeds only, and 45 not started. The 212 problems comprise **189 source-checked partial accounts
and 23 located seeds**. Every representation, back-translation and execution verdict remains unset.

The [reading review](READING-REVIEW.json) accounts for all sections, footnotes, endnotes, figures,
exercises and the table. Both DQ hierarchy figures and nine rendered Baron pages were inspected.
The [bias index](BIAS-INDEX.json) still records chapter 2’s 53 named occurrences; these are not
silently promoted to complete definitions by the new logic examples.

## New candidate requirements

The [concept records](CONCEPTS.json) separate source claims from proposed requirements. Each
candidate gives operation inputs, result meaning, applicability, and linked source cases. These
are meanings to test in a later DSL evaluation, not implementation claims.

| ID | Candidate meaning |
|---|---|
| DQ-C040 | Purpose includes intended success, motivation, timing and possible failure |
| DQ-C041 | Perspective has a holder, assumptions and temporal horizons |
| DQ-C042 | A decision hierarchy classifies choices as given, current or deferred |
| DQ-C043 | Given decisions must be distinguished from aspirations and uncertain conditions |
| DQ-C044 | Reframing changes the question, scope or status of earlier commitments |
| DQ-C045 | Frame agreement should survive challenge from differing perspectives |
| DQ-C046 | Scope can be too narrow or too broad for the purpose |
| TD4-C067 | Deductive validity is conditional on premises, not their factual truth |
| TD4-C068 | Quantifiers have distinct conversion and inclusion rules |
| TD4-C069 | Conditional, biconditional and disjunction meanings must be resolved explicitly |
| TD4-C070 | Relations and quantified witnesses require binding and existence conditions |
| TD4-C071 | A counterexample must preserve premises while defeating the proposed conclusion |
| TD4-C072 | Inference steps can compose while their psychological use remains a separate claim |
| TD4-C073 | Task acceptance, interpretation and inference errors are competing explanations |
| TD4-C074 | Mental models support tentative conclusions and search for incompatible alternatives |
| TD4-C075 | Logically equivalent presentation orders can differ in reported reasoning difficulty |
| TD4-C076 | A test is relevant when a possible observation could challenge the rule |
| TD4-C077 | Content and purpose can activate a practical rule-testing schema |
| TD4-C078 | A warrant connects datum to claim and backing supports the warrant |
| TD4-C079 | Qualifiers and rebuttals preserve the limits and temporal basis of a warrant |
| TD4-C080 | Warrant types are source-specific reasons, not uniformly valid logical rules |

## Problems and their obligations

The [problem records](PROBLEMS.json) retain givens, supplied reasoning, conclusions, unknowns and
meaning checks. An exercise without a printed answer is kept as a requested solution; any later
answer or explanation must be identified as the solver’s work. A source-provided intermediate
framing or inference conclusion remains an execution obligation even without a final action.

| Examples | IDs | What a later evaluation must preserve |
|---|---|---|
| House frame and decision hierarchy | DQ-P01, expanded seed | Frame history, agreed constraints, current questions, deferred choices and unknown final selection |
| Friday dilemma | DQ-P40 | Multiple purposes, attributed expectations, stakeholder commitments and a proposed Saturday option |
| Advertising scope, professional perspective, painting anecdote, budget rule, capacity crunch, photo analogy | DQ-P41–46 | Different framing operations; reported changes distinguished from measured success |
| Opening sandwich argument, comet classification and quantifier conversion | TD-P115–118 | Word meanings, assumption versus fact, legal conversions and the printed variable defect |
| Two existential overlaps, can-be pattern and blood relationship | TD-P119–121 | Witness identity and counterexamples under stated domain assumptions |
| Judy’s train, ordinary if, taxis and letter conditionals | TD-P122–125 | Interpretation-dependent inference and unresolved actual facts |
| Category inclusion, existential exclusion, reciprocal liking and composed rules | TD-P126–129 | Quantifier scope, intermediate steps and an unanswered relational question |
| Atmosphere, conversion, farmer interview, pencil task and hidden chip | TD-P130–134 | Reported responses and rival explanations; hypothetical task acceptance distinct from reasoning ability |
| Category models and the difficult no-A/B syllogism | TD-P135–136 | Optional entities, alternative models and the explicit nonempty-category footnote |
| Figural effects, timing, locations and June/Charles/Kate | TD-P137–140 | Equivalent meaning versus presentation, empirical claims, relation scope and disjunction variants |
| Four-card selection | TD-P05, expanded seed | A-and-7 solution and each card’s relevance, without invented hidden observations |
| Reduced task, repeated shapes, border/circle task and B/3 matching | TD-P141–144 | Test selection, reported changes or contradictions, and tentative cognitive mechanisms |
| Envelopes and beer/age rule | TD-P145–146 | Historical task rules, exact boundary and context-specific performance |
| Mental-model exercise A1, A2, A4, A5 | TD-P147–150 | Exact premises and seven allowed answer forms; no printed worked solutions |
| Repeated exercise A3 and self-reflection B/C | TD-P136 reused; TD-P151 | Earlier source answer and existence assumptions, separate from an unsupplied learner protocol |
| Everyday causal judgment, Bermuda citizenship, agricultural warrants, red-haired sisters and forecast gap | TD-P152–156 | Qualified support, backing, exceptions, time and missing warrants |
| Goal-dependent Cadillac formulation | TD-P16 reused | Same evidence evaluated through a different goal; illustrative vehicles are not merged into one real entity |

Some category counterexamples use the source’s historical assumptions about men and women. Those
assumptions remain attributed and are not promoted to universal claims about identity. The logical
issue can be preserved through explicit category/witness conditions. Similarly, the legal and
medical illustrations are source accounts, not current advice or independently revalidated facts.

## Source issues

This pass records six new issues, alongside the three already pending. They are source questions,
not demonstrated DSL defects. Page-image inspection confirmed the printed wording.

| Issue | Location | Disposition |
|---|---|---|
| Affordability appears as a given in a hierarchy described as decisions only | DQ Figure 4.2 and hierarchy section | Preserve the capability/decision ambiguity; invent no budget commitment |
| `No X are Y` is said to imply `No P are Q` without linking variables | Baron printed p. 78 | Retain literal rule; a reversal to Y/X would be a proposed repair |
| Henle is described inconsistently as locating errors outside versus inside logic | Baron pp. 83–84 | Retain rival accounts and mark the conflicting polarity |
| Charles changes from Scotland to Wales in a footnote | Baron p. 88, footnote 3 | Keep the location mismatch distinct from any derived or corrected model |
| The border is said to be uncovered although the card’s center was hidden | Baron p. 90 | Preserve the revealed violation but flag the literal action inconsistency |
| The warrant paragraph cites Table 10.1 beside a table captioned 4.1 | Baron p. 95 | Locate by actual page/caption and retain the bibliographic mismatch |

The complete source statements, reviewer analyses and affected records are in
[READING-REVIEW.json](READING-REVIEW.json). Repairs are not silently substituted into source accounts.

## Cross-chapter review and remaining work

The frame candidate is refined with operations for changing scope and reopening givens. The
existing conjunction-elimination candidate is reused for Baron’s propositional example; RWC’s
reading status remains partial. Goal-relative evidence is linked to warrants without duplicating
the car case. The review also distinguishes historical backing of a premise from validity of
an unchanged deduction whose premises are assumed true.

Completeness, atomicity, source fidelity, variant identity and independent case admission remain
open across all eight full chapter drafts. Closely related logical variants should not be counted
as independent decision families when later assessing generality. The nine source issues also
need resolution or an explicit decision about how to use them in evaluation.

The [manifest](MANIFEST.json) pins prior inputs and version-local artifacts. The
[checks](CHECKS.json) verify IDs, source locations, figure members, bidirectional references, links,
source hashes and preservation. Foundation v1.0, all earlier drafts, all 111 notebooks, experiments,
data and runtime files remain unchanged. Only the two navigation pages now point to this draft.

During this pass, `EVALUATION-REVIEW.md` appeared separately in the workspace. It was not written
or edited by this inventory pass; the checks record its observed hash as an external addition,
separate from this draft’s artifacts. Its contents are outside this pass’s source inventory.
