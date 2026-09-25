# case-03

## Source passage files (read the part relevant to this case)
- /home/norman/work/paper-copilot/decision-dsl/design/evaluation-pilot/v0.1/source/TD-P03.txt

Source location: Baron 4e, printed p.471 (PDF 487); source/TD-P03.txt
Source question: Should I do the crossword puzzle or work on this book?

## Meaning items to mark
- m1 (concept): Two options: crossword now, or work on the book.
- m2 (relation): Puzzle serves a present goal; working serves avoiding future unhappiness at a deadline.
- m3 (qualification): Missing the deadline is conditional ('if I miss'), not certain.
- m4 (conclusion): No choice is stated — the conflict is left open.
- m5 (qualification): The source frames this as present self versus future self.

## Must not be added
- a chosen option
- a discount rate
- utilities

## Translation X

1. **Situation.** A single decision, subject "s1," carries a formally cited question (exact text and source given as opaque strings). One person entity (n4) is declared. Two time points are defined (n5, unused elsewhere; n6, used below). The decision offers a closed choice between two options (n7, n8), both with unspecified ("?") content.

2. **Question or decision.** The decision cites a specific sourced question but supplies no resolver at all — its policy is explicitly "unknown," so nothing is actually decided; the file only records the setting around an unresolved choice.

3. **Reasoning.** The one stated context is that the person (n4) "expects," under some unstated qualifying condition, that at time n6 they will have an anticipated emotion of sadness — where both the eliciting target and the decision target of that emotion are this same decision. No comparison, rule, or calculation is performed; the policy has no rules to run.

4. **Conclusions.** Resolving the decision returns "unresolved," reason "No source-grounded resolver is supplied," consistent with its "unknown" policy type. The contexts query simply echoes back the single "expects" statement described above.

5. **Qualifications.** The emotion is anticipated, not felt, and is nested inside "expects," so it is reported as the person's expectation about a possible future feeling, not an observed fact. It is further qualified by an unstated ("?") condition, so even the expectation itself is conditional on something the program never states. The cited question's source does not function as a decision policy.

6. **Could not interpret.** The decision's subject, the two option contents, the unstated qualifying condition, the exact question text, and the source pointer are all opaque placeholders; nothing further about what is being decided, or why sadness is specifically anticipated, can be recovered from structure alone.


## Translation Y

1. **Situation**

A single decision, "puzzle-or-book," concerns an entity called "author," choosing between doing a crossword puzzle and working on a book/manuscript. Two times are defined: "now" and "after the manuscript deadline." The cited source question is "Should I do the crossword puzzle or work on this book?" (Baron 4e p.471).

2. **Question or decision**

The decision has two closed alternatives, "puzzle" and "work," each with unspecified (?) answer content — the program does not state what choosing each option would concretely mean.

3. **Reasoning**

The only reasoning content is a single reported context: the author expects that, under an unstated condition (?), at the later time (after the manuscript deadline), they will feel an anticipated emotion of sadness, where both the eliciting target and the decision target of that emotion are the puzzle-or-book decision itself. No policy rule is declared, so nothing is computed toward selecting puzzle or work.

4. **Conclusions**

Query "result" (resolve puzzle-or-book) returns status "unresolved," reason "No source-grounded resolver is supplied" — consistent with the decision's policy being explicitly "unknown." Query "stated-context" returns exactly the one expectation content described above, unaltered from the program's declaration (it is not evaluated to true/false since it involves an unspecified condition and an anticipated, not asserted, emotion).

5. **Qualifications**

The sadness is explicitly "anticipated," not "felt" — a projected future state, not a current one. It is attributed as the author's expectation ("expects"), not asserted as fact by the program. The policy is explicitly marked unknown, with its basis stating that the cited source "poses the conflict and gives no resolution," so the program's own inability to resolve the decision directly mirrors what it says about the source.

6. **Could not interpret**

The guarding condition of the author's expectation is written as an explicit unknown (?) in the program — the program does not say under what condition the anticipated sadness would occur. Likewise, the concrete meaning of choosing "puzzle" versus "work" (the answer content of each option) is left unspecified (?) rather than given a value.

