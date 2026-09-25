# Response to the evaluation review

September 24, 2026. Responds to the second [EVALUATION-REVIEW.md](../../../EVALUATION-REVIEW.md)
without editing it. The [protocol](PROTOCOL.md) implements the existing foundation contract;
inventory v0.6, the foundation snapshots, the existing pilot source extracts and historical
experiments remain unchanged. This release updates evaluation preparation and grading rules,
not DSL coverage scores.

| Review finding | Concrete change | Evidence still needed |
|---|---|---|
| 1. Answer-bearing questions | All 648 records receive a preparation state; legacy questions/titles are quarantined. Ten cards provide source questions or explicit nulls. | Source review for the other 638 records; independent review of the ten drafts |
| 2. No numerical oracle | Targets require procedure, intermediates, units, assumptions and origin. TD-P195 has exact branch masses and .88/.90 totals; other cards demonstrate source, derived and conflicting targets. | Curate all genuinely computational cases; a digit scan cannot decide which these are |
| 3. Unbounded labels | Four fixed obligation modes, separate verdicts/statuses, and detailed notes. Mixed tasks use several obligations. | Semantically adjudicate legacy labels; no automatic 125-to-four migration is claimed |
| 4. Design/test reuse | The split register labels all current cases development and reserves additional units prospectively with explicit exposure/overlap review. | Certify clean related-case clusters before a held-out claim; no clean holdout currently claimed |
| 5. Copied answers | Require intermediate/dependency checks, a boundary-crossing input change, necessary-premise removal and negative controls. The TD-P195 checker rejects constant and wrong-number controls. | Actual DSL traces and controls; the Python oracle is not a DSL result |
| 6. One-sentence meaning checks | Ten preparation cards contain 54 separately identified essential meaning items. Grades require representation and reader anchors. Independent marking/adjudication is specified. | Source-blind reader outputs and a second reviewer; card completeness is still provisional |
| 7. Meaning in names | Test consistent identifier/display-label anonymization while retaining declared semantic definitions; include a changed-premise familiar example. | Run both ordinary and renamed representations in clean contexts |
| 8. Partial and scope | `partial` explicitly fails acceptance. Candidate, admitted, source-unresolved and unreviewed counts stay separate; full-record and fragment results cannot be substituted. | Independent admission and item-level evidence before any new `full` verdict |
| 9. Delayed baseline comparison | A 20-case development comparison is selected now, with prose, typed JSON and DSL under shared semantic definitions and matched task/budget requirements. | Freeze models/prompts/settings, complete cards and run paired comparisons; no benefit claim yet |
| 10. No complete pilot | Ten diverse preparation cards and seven-step status fields make missing steps visible; exact reference/checker controls have run. | The ten-case seven-step DSL/LLM pilot **has not run**; source-blind reconstruction and independent review are still required |

## Corrections and qualifications

The [reproducible audit](AUDIT.json) confirms 648 records, 645 accounts, 641 identical
question/title fields, 125 top-level obligation labels, 100 singleton labels, 388 records carrying
`required_for_supplied_reasoning`, 163 of those with digits in givens, and 96 with no digit in their
top-level conclusions. These are review flags, not automatic evidence that all 641 questions leak
an answer or that all 96 need a numerical target. Ages and dates can occur in noncomputational tasks.

There are 758 meaning-check **entries**, averaging **1.175 per account**, rather than 1.07.
749 distinct strings occur; **746 occur exactly once**. Entries can contain several sentences;
the script does not claim to have segmented sentences. There are also eight conclusions in later
chapter stages beyond the 726 top-level conclusions. A new evaluator must inspect those stages
and variant-only accounts rather than grade only the top-level fields.

For **TD-P195**, the review's .88/.90 calculation is correct under equal error costs and choosing
the more probable disease after each result. The book prints the error-rate argument, not these
accuracy totals or a complete treatment-utility model. The card therefore distinguishes the
source replay from the auxiliary reviewer-derived benchmark. The reference checker verifies
joint masses as well as totals; changing T's false-positive rate from .20 to .05 makes its accuracy
.91 and reverses the benchmark preference. Removing the prior blocks these numeric totals but
does not by itself erase the source's error-rate comparison.

Deleting an arbitrary premise is not a universal answer-copy detector. Redundant support or a
robust preference can leave a legitimate final answer unchanged. The protocol tests the affected
intermediate support, justified changes across a boundary, and actual dependencies. Conversely,
passing a small public fixture set is not proof that an arbitrary candidate has a genuine derivation.

**RWC-P34** supplies a theory classification of conceptual relations. Returning the label
`knowledge-what` does not demonstrate a computation. Its prepared obligation is semantic
representation with attribution. **DQ-P01** demonstrates another risk: a source can leave a choice
open at one stage and report it later. The whole account must preserve both, even when the complete
preference procedure remains unavailable.

The 29 units outside the completed numbered-chapter pass are not 29 certified unseen units.
Some have existing reviews or seeds; many are closely related editions, excerpts and companions.
The split is a prospective reservation with an exposure audit requirement. It does not rewrite
their history or remove them from the local coverage boundary.

Anonymization must preserve the information the representation legitimately needs. Renaming an
identifier is a control; deleting its semantic definition changes the available evidence. The
renamed test assesses recoverable structure modulo an explicit mapping, not magical recovery of
English labels that have been deliberately removed.

## What this release establishes

It establishes a concrete evaluation contract, a reproducible inventory audit, a complete
preparation queue, ten draft examples, prospective split restrictions, a 20-case comparison
specification and passing reference/checker controls. It establishes **no new accepted cases,
DSL coverage, source-blind reconstruction, independent semantic review or comparative advantage**.
The [verification record](CHECKS.json) reports artifact consistency and preservation separately.

The next evaluation run must use a fresh source-blind translator context and an independent
second reviewer. Those steps were not simulated by the author of these cards. The ten-case run
must be completed and failures retained before expanding to bulk DSL translation.
