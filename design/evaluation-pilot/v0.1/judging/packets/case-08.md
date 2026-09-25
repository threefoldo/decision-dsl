# case-08

## Source passage files (read the part relevant to this case)
- /home/norman/work/paper-copilot/decision-dsl/design/evaluation-pilot/v0.1/source/TD-P327.txt

Source location: Baron 4e, printed p.358 (PDF 374); source/TD-P327.txt
Source question: How much should be spent to save one human life?

## Meaning items to mark
- m1 (concept): Two uses of money with different cost per life saved.
- m2 (relation): The comparison depends on whether the decision maker can actually redirect funds.
- m3 (conclusion): Conditional: redirect → 6,000 lives, better; cannot redirect → the one-life spending is not necessarily wrong.
- m4 (qualification): 'Other things being equal'; consistency is not the only virtue.

## Must not be added
- that the physician can redirect funds
- a value of a life

## Translation X

1. **Situation**

A physician in private practice faces a spending decision. A "spending" dimension holds a $6,000,000 budget and a $1,000 vaccination cost per life. A "redirection" dimension records whether this particular decision maker can redirect the money, bound to "impossible." The cited source question is "How much should be spent to save one human life?" (Baron 4e p.358).

2. **Question or decision**

One closed decision, "spend-six-million," offers "heroic-procedure" and "vaccinate."

3. **Reasoning**

lives-if-redirected is computed as the ratio of the budget to the per-life vaccination cost (6,000,000/1,000). The policy (reported, Baron p.358: "redirecting is surely better if feasible, other things equal; if not feasible, spending on one life is not necessarily wrong") chooses "vaccinate" only if physician-can-redirect equals "possible"; otherwise it chooses "heroic-procedure."

4. **Conclusions**

lives-saved-if-redirected computes to 6,000 — the number of lives $6,000,000 could fund vaccinations for. Because physician-can-redirect is bound to "impossible" rather than "possible," the equality check in the policy fails, so the rule does not fire and resolution falls to "otherwise": physician-result resolves to "heroic-procedure." No query failed.

5. **Qualifications**

The policy is attributed as "reported," sourced to Baron p.358, including its explicit caveat that spending on one life is "not necessarily wrong" when redirection isn't feasible — this caveat is what licenses the otherwise-branch outcome as acceptable rather than merely a fallback. physician-can-redirect is a stipulated bind, not derived from anything else in the model or from an observation.

6. **Could not interpret**

No justification is given within the program for why physician-can-redirect is fixed to "impossible" for this decision maker specifically (described only as "physician in private practice") — it is simply asserted rather than derived from any other declared fact.


## Translation Y

1. **Situation.** A **ratio** dimension n2 (unit n3) with two large values, 6,000,000 and 1,000. A **nominal** dimension n4 (labels n5/n6). A second **nominal** dimension n7 whose two labels are literally "possible" and an anonymized token; a value is bound to the anonymized (non-"possible") category. A decision (n13) cites a question and names one person entity.

2. **Question or decision.** The decision offers a closed choice between n4's two labels, to be resolved by testing whether that bound value's category equals "possible."

3. **Reasoning.** A ratio of 6,000,000 to 1,000 is computed as 6,000 — an unrelated standalone calculation. Separately, the decision's rule tests whether the bound value equals the "possible" category; since it was bound to the *other* label instead, this nominal equality test is false.

4. **Conclusions.** The ratio query returns 6,000. The decision resolves cleanly to its fallback option (n4's first label), because the "possible" test failed and the rule that would have chosen the second option was never triggered.

5. **Qualifications.** The rule's policy is attributed as "reported," from a cited but opaque source. Nothing here is asserted as adopted or occurred — resolution only names a chosen option, not an executed action.

6. **Could not interpret.** What the 6,000,000-and-1,000 ratio quantities represent (they play no role in the decision itself), what n4's two outcomes mean, and what the anonymized second category of n7 stands for (as opposed to its un-anonymized sibling "possible") are all unrecoverable. That "possible" alone survived anonymization is a curiosity, not an informative clue to subject matter.

