# case-12

## Source passage files (read the part relevant to this case)
- /home/norman/work/paper-copilot/decision-dsl/design/evaluation-pilot/v0.1/source/TD-P465.txt

Source location: Baron 4e, printed p.518 (PDF 534), Hsee & Kunreuther (2000); source/TD-P465.txt
Source question: If you are to insure one, which one will you insure?

## Meaning items to mark
- m1 (concept): Two vases, same price, perfectly correlated damage.
- m2 (concept): Two insurance contracts, same $200 payout, premiums $12 vs $10; only one affordable.
- m3 (qualification): Subjective values $800 and $200 do not change the payout.
- m4 (conclusion): The cheaper policy dominates in money.
- m5 (conclusion): Most subjects nevertheless chose to insure the loved vase — a reported finding, not the computed recommendation.
- m6 (qualification): Consolation is the source's proposed explanation, not quantified.

## Must not be added
- a damage probability
- a quantified consolation utility
- a claim that insurance prevents damage

## Translation X

1. **Situation.** An **affine** dimension n2 (unit n3), starting from a zero position. A **nominal** dimension n4 with two labels. A helper decision (n14, with no options of its own) computes two shifted positions from two different starting offsets: one branch starts at −12, the other at −10, and both are then shifted by +200.

2. **Question or decision.** A second decision (n18), which cites a question and names one person entity and two object entities, chooses between n4's two labels based on the outcome of the helper decision's internal logic.

3. **Reasoning.** Zero shifted by −12 gives −12; zero shifted by −10 gives −10. The −12 position shifted by +200 gives 188; the −10 position shifted by +200 gives 190. The helper decision then checks two things: is the shifted result of the −10 branch (190) greater than that of the −12 branch (188)? And, independently, is the raw −10 offset greater than the raw −12 offset? These two are combined with "and."

4. **Conclusions.** Both sub-conditions are true (190 > 188, and −10 > −12), so their conjunction evaluates to true. The second decision's rule fires on that true value and chooses its second option; its fallback option is never reached. In effect, applying the same +200 shift to both starting points preserved their original relative order.

5. **Qualifications.** The second decision's policy is attributed as "hypothesis" (an authored account), unlike most other cases seen, which are "reported." It cites a sourced question and involves one person and two objects, but their roles beyond being named entities are not stated anywhere.

6. **Could not interpret.** What the affine positions (−12, −10, the +200 shift) and the two nominal outcome labels represent, and who the named person and two objects are, cannot be recovered from the anonymized tokens.


## Translation Y

1. **Situation**

A buyer is deciding which of two vases to insure. Money is tracked on an affine "money" dimension relative to a zero starting point. The "loved" vase's policy costs a $12 premium; the "other" vase's policy costs $10. Both policies, if the vase is damaged, pay out $200. The entities record that the loved vase is worth $800 to the buyer and the other vase $200 (as short descriptive phrases only). The cited source question is "If you are to insure one, which one will you insure?" (Baron 4e p.518, Hsee and Kunreuther 2000).

2. **Question or decision**

One closed decision, "insure-one," offers "insure-loved" and "insure-other." A separate, alternatives-less "state-comparison" decision exists only to hold defined comparison content, with its own policy explicitly unknown ("content only").

3. **Reasoning**

Net money positions are computed by shifting from the zero start: after premium, then after a $200 payout if damaged. Loved vase: -12 (intact) or 188 (damaged). Other vase: -10 (intact) or 190 (damaged). state-comparison defines other-better-if-damaged (190>188, true) and other-better-if-intact (-10>-12, true), then money-dominance as their conjunction. insure-one's policy (attributed as a "hypothesis," not "reported": "money-only comparison; both vases are damaged together or not at all and each policy pays 200 dollars") chooses insure-other if money-dominance evaluates true, otherwise insure-loved.

4. **Conclusions**

money-if-damaged-loved computes to 188, money-if-damaged-other to 190. dominance evaluates to true. money-choice resolves to insure-other. No query failed.

5. **Qualifications**

insure-one's policy is explicitly a "hypothesis," not a reported source claim, and the program itself flags it as a simplified money-only framing with a stated assumption (both vases damaged together or not at all, flat $200 payout). The question's source citation applies to the decision being posed, not to this particular simplifying hypothesis.

6. **Could not interpret**

The vases' stated worth to the buyer ($800 loved, $200 other) plays no role in any computation or query — only the premiums (-12, -10) and the flat $200 payout are used; the program never explains why these worth figures are recorded but not used.

