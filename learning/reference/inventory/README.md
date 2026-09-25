# Working concept and problem inventories

This is the first working inventory under [Foundation v1.0](../../../FOUNDATION-v1.0.md) and
the unchanged [local-literature-v1 source set](../LOCAL-LITERATURE-v1.json). Start with the
[readable inventory and examples](v0.1/INVENTORY.md).

The draft accounts for all 42 source files as 76 reading units. It carries forward the 26 broad
candidate families and 27 located problem seeds, adds 17 concept requirements checked against
selected source passages, and adds three problem examples. Four problem accounts, including the
existing course-choice example, now have explicit reasoning, conclusions, unknowns, and evaluation
obligations. These are **candidates, not admitted cases or passing DSL representations**.

This draft is deliberately separate from the immutable foundation release and existing experiments.
It supplies a place to finish the inventories without treating convenient examples or implemented
keywords as the boundary. No grammar was changed, notebook edited, or experiment rerun.

## Records and their meaning

| Record | Contents | What its presence does not establish |
|---|---|---|
| [Sources](v0.1/SOURCES.json) | Source hashes, available extents, identical-copy links, and a complete assignment to reading units | That every passage has been read or all requirements found |
| [Concepts](v0.1/CONCEPTS.json) | The inherited families and new candidates, each with provenance, required meaning, an operation contract, and an authored contrast | New grammar primitives, implemented operations, or representational coverage |
| [Problems](v0.1/PROBLEMS.json) | Located seeds and selected source accounts, with conclusions separated from premises | Complete source-case admission, an executable program, or a passing verdict |
| [Manifest](v0.1/MANIFEST.json) | Versions and hashes of this draft and the documents it uses | A frozen, complete acceptance inventory |
| [Checks](v0.1/CHECKS.json) | Source identity, cross-references, local links, and preservation checks | Independent semantic review or experimental evidence |

Concept requirements state what meaning must survive, independently of the current grammar. An
operation contract identifies its inputs, result meaning, and applicability. The contrast is our
diagnostic illustration and is never counted as another literature problem. A candidate derived
from a source is a project interpretation; it is not a requirement quoted from the author.

Problem records distinguish the source question from any question paraphrased for the inventory.
Their source accounts retain attribution, context, chronology, qualifications, and unknowns. A
supplied conclusion is comparison evidence, not a resolving premise. Representation,
back-translation, and execution verdicts remain unset until those evaluations actually occur.

## How to finish the inventory

1. **Read each available unit.** Cover its full available text and relevant figures/tables. Existing
   summaries guide discovery but do not replace original passages. The ledger retains the papers,
   booklets, companion material, excerpts, and other book pages alongside the 47 main chapters.
2. **Extract independently reviewable requirements and complete problem accounts.** Record precise
   source locations, assumptions, attributed theories, contrasts, and unresolved details. Discover
   all supported cases in a passage; preserve materially different variants and cross-chapter cases.
3. **Review identity and overlap.** Merge equivalent requirements with their provenance intact;
   retain competing accounts. Identical file copies share reading units. Different files or editions
   are not semantically deduplicated merely because their titles match.
4. **Close a reading unit explicitly.** Record its reviewed requirements and problems, or a reason
   that a particular passage adds none. Check that nothing was omitted because the DSL lacks it.
   A chapter containing one source-checked example is still open. Bibliographies and supporting
   matter remain visible until dispositioned; citations do not admit unavailable full texts.
5. **Freeze the complete inventories before acceptance evaluation.** Record inclusion/exclusion
   reasons and unresolved review issues. Every in-scope requirement must be accounted for. Neither
   a count of examples nor completion of these four selected accounts closes the source set.

Reading states are `not_started`, `existing_seeds_only`, and `selected_passages_only` in this draft.
No unit has a completeness claim. Family candidates are not atomic requirements or a coverage
denominator. `source_checked_candidate` and `source_checked_partial_account` mean a same-author
check against selected passages; they do not mean independent review or complete chapter reading.

## Applying the foundation to incomplete sources

Evaluate the account at the extent and level actually supplied by the text:

- Back-translate the later DSL plus declared semantic definitions without giving the translator
  the original source; compare concepts, relations, reasoning, conclusions, and qualifications.
- Where the source supplies reasoning and a conclusion, execute that reasoning at the appropriate
  stage and compare the result. A supported intermediate rejection still matters when the larger
  decision has no final selection.
- Attribute reasoning to its holder. An author's critique of an actor's choice does not reveal the
  actor's original deliberation. One passage can contain an executable critique and missing actor reasoning.
- Match the level of the source task. A qualitative operation example does not supply numerical
  coordinates; preserving it does not license claiming a numerical result.
- Keep source uncertainty, unresolved extraction, language limitations, and missing implementations
  separate. An incomplete decision can be faithfully represented; an unreviewed requirement cannot
  be counted as covered.

## Provenance of this draft

The selected checks used the locally supplied DQ EPUB, Baron fourth-edition PDF, *Reasoning with
Concepts* chapter 3, and the archived Bechberger–Kühnberger paper. PDF text was extracted to temporary
files with `pdftotext`; selected passages were read directly. The EPUB passage was read from its
HTML member. No new literature was acquired. No figures or numerical derivations were validated
for this draft; none of the new entries claims a quantitative replication.

Other entries were carried forward from the existing checklist and problem register with their
unreviewed status retained. The manifest pins those inputs. Preparation and source checks were
performed by the same Codex assistant in this session; there was no independent reviewer, separate
LLM back-translation run, or DSL evaluation. The [inventory review](v0.1/INVENTORY.md) states the
specific reading boundaries and the unfinished work.
