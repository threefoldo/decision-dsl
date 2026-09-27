# Local datasets for verifying Decision DSL programs

**2026-09-25 · Foundation v2.4 · source suitability review.**

The strongest starting material is **SCRUPLES personal narratives, CaSiNo negotiations, selected
Amazon reviews, ChangeMyView discussions, and PersuasionForGood conversations**. These contain
language about goals, reasons, conflicting considerations or commitments alongside a reported or
recorded choice. They are closer to the current design than a large collection of numerical gambles.

Use selected Psych-101 tasks and the book cases as complementary checks. Surveys, behavioral logs
and persona collections have useful narrower roles, but should not all be treated as equivalent
decision-verification datasets.

The [complete catalog](DATASET-CATALOG.md) covers **69 review units**, including source families,
subsets, derived collections and unavailable releases. This is not a count of 69 independent
datasets. [The inventory](DATASET-INVENTORY.json) records paths, availability, counts, review depth,
permitted claims and limitations. [The Psych-101 table](PSYCH101-SCREENING.csv) covers every one of
its 76 local experiment identifiers.

## Scope and evidence

Reviewed the Decision DSL repository and the shared `../data/` collection. Followed its `surveys`
and `persona-questionnaire-v1` symlinks into the local `survey-reversal` project. This includes the
public persona archive, not just the smaller corpus copied into Decision DSL. Unrelated sibling
projects and arbitrary home directories were outside the search.

Methods included file inventories, local source cards, manifests, archive member lists, schemas,
selected original records, full counts for smaller tables, and metadata reads for large survey and
Parquet files. Psych-101 was fully parsed and recounted; its SHA-256 still matches its acquisition
manifest. Large archives were sampled rather than all rehashed or semantically reviewed row by row.

No source data, historical split, notebook or DSL implementation was changed. No new experiment,
external download, access request or benchmark split was performed. R01's answer holdout was not
opened. Dataset admission and source-case quality review remain separate work.

## What a dataset can verify

| Verification question | Required evidence | What a successful check establishes |
|---|---|---|
| Does the representation preserve the case? | Original text, attribution, options, conditions, uncertainty and reported reasons | Source compatibility and meaningful reconstruction |
| Does a proposed path reach the observed choice? | Context and an explicit choice, with a declared library and supplied preferences | Choice fit under v2.4; the construction target may be known |
| Are intermediate steps compatible with evidence? | Recorded requests, samples, revisions, commitments or stated reasoning | Agreement with those observable steps or reports |
| Does an operation produce the specified consequence? | An explicit rule or worked derivation with sufficiently complete premises | Conformance to that rule or source account |

None of the inspected datasets provides a general gold record of people's complete private
reasoning. The strongest cases constrain several parts of a path, rather than just its final label.
Program checks still need admissible rule sources and correct dependencies. Agreement with a label
cannot excuse an invented rule or a change in what the source says.

Human choice, normative correctness, a self-reported reason, a rater's judgment, and a later outcome
must remain distinct targets. An optional later predictive study could use untouched observations,
but that is a separate claim, not a reinstatement of v2.2's required evaluation gate.

## Recommended sources for the first cases

| Source | Local evidence | What to verify first | Preparation needed |
|---|---|---|---|
| **SCRUPLES Anecdotes** | 32,766 narratives: 29,571 marked historical and 3,195 hypothetical | Personal preferences, competing reasons, conditional choices and compromises | Extract the author's action separately from the audience's moral judgment; preserve whether the account is retrospective or hypothetical |
| **CaSiNo** | 1,030 negotiations; 14,297 utterances; participant priorities and reasons | Offers, clarification, concessions and acceptance under stated preferences | Identify the actor, the offer under discussion and which private information that actor could use; keep outcome scores separate |
| **Amazon source samples** | Original selected review/product records across 34 categories, plus richer individual packets | Purchase/use/return accounts; functional needs, price/quality tradeoffs and uncertain applicability | Admit records with an explicit decision; distinguish pre-purchase reasons from later experience and retain missing alternatives |
| **ChangeMyView** | Discussion trees, successful replies, delta responses and argument text | Concept interpretation and revision of an expressed position | Separate original argument, reply, revision and success metadata; edited opening posts can contain later information |
| **PersuasionForGood** | 1,017 conversations; 20,932 utterances in one canonical archive directory | Requests, stated willingness, commitment and actual donation as different events | Choose the exact target event; distinguish the speaker roles and later survey/outcome fields |

Counts above were obtained directly in this review where stated in the inventory. The sources are
available now, but every row is not automatically a usable case. The first collection should select
complete episodes with an identifiable actor, an explicit target and enough relevant context.

### Three concrete starting cases

**1. A conditional household compromise — SCRUPLES.**
In `anecdotes/train.scruples-anecdotes.jsonl`, physical line 9, record
`cyOvGThagb9I724Hh32DdzLNcnqgumLo` / post `atqc2h`, a person likes an expensive conditioner while
their spouse strongly dislikes its smell. The reported resolution is to use different products
depending on whether the spouse is home or expected to be away.

This is a strong first case for the current goal: personal reasons, disagreement, alternatives
and a conditional resolution are supplied in ordinary language. A representation should preserve
the expense and smell considerations, whose preferences they are, and the qualification on the
reported behavior. It should not turn the story into “always choose the cheapest product” or treat
the crowd's `RIGHT` label as the author's selected action. The archive is available
[here](../../../data/decision-corpus/ethical-scruples/anecdotes-v1.0.tar.gz).

**2. An offer clarified before acceptance — CaSiNo.**
Conversation `utterance_0` contains a misunderstanding about who would give the firewood, a
clarification, another offer and the final `Submit-Deal` / `Accept-Deal` utterances 11 and 12.
The conversation metadata also preserves each participant's resource priorities and supplied reasons.

A candidate program must track the recipient of an offer and the correction of its interpretation.
It can be checked against the observed acceptance and declared priorities. Post-negotiation
satisfaction and points are outcomes, not premises for the participant's earlier choice. The
[local archive](../../../data/decision-corpus/negotiation-casino/casino-corpus.zip) and
[source guide](../../../data/decision-corpus/negotiation-casino/upstream/data.README.md) preserve
these distinctions. Stated priorities constrain a plausible account; they do not prove which
negotiation strategy was used.

**3. Intention and action disagree — PersuasionForGood.**
Conversation `0` includes a statement of willingness to donate $0.20 at utterance `19`. Its metadata
records `intended = 0.2` but `donation_ee = 0.0`. This was checked in the actual local archive.

This is a useful negative case: a program that converts the stated intention directly into an
observed donation changes the evidence. The spoken commitment can be represented and checked;
the reason for the later zero donation is not supplied by that statement and must remain a gap.
The ZIP has two equivalent directory spellings of the corpus; count one, not both.
[Local source](../../../data/decision-corpus/dialogue-persuasion-for-good/persuasionforgood.zip).

### Two further source checks

The [phone-stand review](../../../data/decision-corpus/consumer-reasons/amazon-phone-stand-1/source.review.json)
explicitly connects purchase to hands-free phone use with a portable keyboard. It also describes
weight, case compatibility and limitations on carrying it. This supplies several relevant reasons,
but not an exhaustive list of products considered. Verify those stated relationships without
inventing a comparison set or treating later experience as known at purchase time.

The first sampled ChangeMyView thread, `t3_2ro9ux`, debates what “natural” means. Reply
`t1_cnhrvq7` awards a delta and explains that broadening the definition made it unhelpful. This
offers explicit conceptual reasoning rather than only a binary success label. However, the opening
post also includes an edit summarizing the resolution: it cannot be used wholesale as an untouched
pre-revision context. [Local archive](../../../data/decision-corpus/dialogue-cmv/winning-args-corpus.zip).

## Useful complementary datasets

### Psych-101: select tasks, not the entire collection as one benchmark

The public training file contains **60,092 transcripts and 10,681,650 response markers across 76
literal experiment IDs**. Its hash matches the original local manifest. The 76 identifiers are not
the paper's differently defined 160 settings. A response marker may be a keypress, rating, recall
item or choice; it is not a uniform decision-count denominator.

| Local experiment | Records | Relevant verification | Main limitation |
|---|---:|---|---|
| `hebart2023things/exp1.csv` | 11,122 | Concept similarity and odd-one-out selections | Object names and selected keys do not supply the feature meanings or similarity rule; those need an admitted library |
| `hilbig2014generalized/exp1.csv` | 73 | Alternative ways of combining four expert ratings with specified validity order | Can constrain a candidate rule composition, but the actual strategy is not recorded; mainly a controlled complement |
| `badham2017deficits/exp1.csv` | 85 | Category distinctions and revision after feedback | The correct category and the participant's response are different observations |
| `levering2020revisiting/exp1.csv`, `exp2.csv` | 126 + 102 | Category assignment versus typicality ratings | Membership, typicality and task reward must not collapse into one quantity |
| `wulff2018sampling/exp1.csv` | 3,942 | Sampling, stopping and final choice under initially unknown outcomes | Observed information gathering constrains the path, but does not reveal the person's stopping rule |
| `zhu2020bayesian/exp1.csv`, `exp2.csv` | 55 + 73 | Related concept meanings, negation and conditional judgments | Elicited probability estimates are human reports, not normative answers or rules |

Other experiments are cataloged in [the screening table](PSYCH101-SCREENING.csv). Gambling,
memory, motor-response and reward-learning tasks can provide narrow controls. They should not
dominate verification of a DSL whose main purpose is uncertain meanings and incomplete decision
accounts. Within transcripts, feedback after a response is later information; retain that order.

### Surveys, controlled effects and social behavior

- **Many Labs 1** has 6,344 cleaned rows and local questionnaire wording, including framing and
  sunk-cost variants. It can test whether condition wording changes the represented account.
  **Many Labs 2** has a local 7,263-row Slate 1 file, but needs item-text and coding alignment.
- **GSS** has 75,699 rows and 6,943 variables. It supplies real responses to vague questions and
  population context, but usually no explanation. The 30 R01 profiles and their DSL migration are
  copies of this evidence, not another dataset. GSS is useful for testing honest underdetermination.
- **OpenNeuro ds003745** contains actual behavioral event files despite its `-meta` directory name:
  426 TSVs and 27,354 rows across 97 subject IDs. Sampled trust-game records distinguish partner,
  choice and later reciprocation. Do not assume that every task described in the README is local.
- **OpenNeuro ds004532** contains 137 event files and 116,777 event rows. Stimuli, responses and
  feedback can check temporal modeling, with task-specific decoding still needed.
- **The correction experiment** has 1,104 rows for 276 participant IDs, but the score table and
  codebook do not provide complete scenario/question text. It cannot yet support a full semantic
  explanation check. **Choices13k** contains 13,006 gamble problems; its 14,568 selection rows
  report aggregate rates, not individual reasoning paths.
- **Big Five/IPIP** contain self-report responses and some background information. Their 19,719
  and 1,015,341 rows do not make them event-level decision explanations. A profile from one source
  cannot be attached to an unrelated actor from another dataset as if they were the same person.

### Other natural-language sources

**RealPersonaChat** is especially relevant for future person-specific context: the local versioned
ZIP contains 13,583 Japanese dialogues and linked interlocutor profiles. Its catalog's tiny stored
size omits that external-source ZIP. It is available, but it does not label every dialogue as a
decision; select episodes that actually report a choice.

**Wikipedia deletion discussions** offer recommendations, reasons and an explicit closure with a
rationale. Start with an individual's recommendation; representing collective closure adds roles,
authority and policy questions. **Chromium** contains useful objections and requests, but a reliable
accept/merge target and full patch context were not established by the sampled records.

**SHP**, **Stack Exchange questions**, **HappyDB** and **Druglib** can supply additional episodes
after filtering. Their labels require care: SHP's preference label concerns replies' popularity;
Stack Exchange's local acquisition contains questions without answers; HappyDB often reports happy
events without a decision; Druglib reviews often report experience rather than a treatment choice.
The catalog records their actual local counts and these limitations.

## Available sources with narrower roles

| Source family | Appropriate use | Why it is not a first choice for this design |
|---|---|---|
| MIND, KuaiRand, Complete Journey | Exposure/history and observed item selection | Stated reasons and actual consideration sets are incomplete; MIND's local test split lacks click labels |
| Instacart derivative | Set-valued outputs | This derivative has baskets but no per-basket exposure, prices or shopper history |
| EdNet | Observable action sequences and answer revisions | Full semantic task context and reasons are not established by the event schema |
| Lichess | Legal actions and replayable state transitions | A different bounded problem domain, with no recorded move reasons |
| SCOTUS, Voteview plus GovInfo | Actor-specific institutional choices linked to text | Context joins, chronology and policy knowledge need work; many metadata fields are outcomes or fitted summaries |
| HMDA and MIMIC demos | Event/actor distinctions and chronology | Structured records with incomplete decision policies; full clinical data are not local and outcome accuracy is not a measure of reasoning validity |
| SBIC and SCRUPLES Dilemmas | Attributed judgments and disagreement | Rater interpretation must not become an action or a fact about another person |
| LIGHT and Gutenberg | Fictional context/action and source-faithful authored reasoning | Keep human role-play and fictional characters separate from real-world behavioral evidence |
| Book cases and authored DSL controls | Explicit rule consequences, semantic contrasts and counterexamples | Normative or stipulated consequences verify their declared account; they do not verify an unobserved human process |

## Persona collections, duplicate sources and unavailable data

The full catalog includes all ten locally acquired **Nemotron regional releases**, **PersonaHub**,
**FinePersonas**, **Synthetic-Persona-Chat**, **PersonaChat**, **Latin American personas**,
**Persona-100k**, **MatrAIx**, and the two **SynthLabs** entries. Their roles differ:

- Nemotron, FinePersonas, Latin American personas, Persona-100k and Synthetic-Persona-Chat are
  generated material. PersonaHub also contains generated reasoning examples. They can support
  authored stress cases, but their outputs are not independent human verification labels.
- PersonaChat provides persona-conditioned dialogue with distractor candidates. It can check
  consistency with its supplied persona, while preserving its role-play/benchmark construction.
- MatrAIx's manifest distinguishes 599,847 source-grounded rows from 400,000 synthetic rows.
  Source-grounded descriptions can still include inferred attributes; they are not automatically
  measured personal preferences or observed choices.
- PersonaHub remains partially acquired according to its local status records. The SynthLabs
  entries contain metadata rather than accessible records. FinePersonas embeddings listed as
  remote-only are not local verification inputs.

The Amazon full-scan audit records approximately 571.5 million reviews, but full raw archives were
not found under the reviewed roots. Available local samples are usable; the historical scan count
must not be reported as the number of locally available review records.

Questionnaire reference directories copy the original surveys and MatrAIx files. R01 and the v0.2
migration overlap. Amazon drafts and personal-life extraction/review stores repeatedly wrap the
same source narratives. Their generated annotations and previous semantic verdicts can help locate
cases, but are not independent observations or new gold answers.

Raw **Psych-101-test, MOBIS, INTERACTION, Ego4D, STORIUM, the randomized chatbot study**, and an
admitted **employment/hiring dataset** are absent from the inspected locations. Full MIMIC data
and the missing congressional nominations are also not supplied by their available demo/partial
collections. This review did not retry historical access failures or expand acquisition.

## Recommended first verification collection

Prepare a small, source-checked collection around the five recommended source families:

1. A conditional compromise from SCRUPLES, preserving both people's preferences.
2. A CaSiNo clarification and acceptance, preserving who offered what to whom.
3. An Amazon purchase/use account with an explicit reason and a missing alternative set.
4. A ChangeMyView revision with an explicitly reported conceptual reason.
5. The PersuasionForGood intention/action mismatch as a required negative case.
6. A controlled category or information-search case from Psych-101.
7. A qualitative book case with an explicit supplied reasoning rule.

For each, identify the actor and target, retain exact source locations, list supplied facts and
preferences, identify available rules, and state the conclusions the evidence can and cannot
support. A record with no actual selection can still test preservation of an incomplete account;
it must not be scored as a successful reconstructed choice.

The immediate design question is whether the same representation can handle these distinctions
without inventing rules, promoting reported reasons to objective facts, or filling missing context
with a convenient answer. Dataset size is secondary to having evidence capable of exposing those
errors. Implementation remains deferred.
