# case-04

## Source passage files (read the part relevant to this case)
- /home/norman/work/paper-copilot/decision-dsl/design/evaluation-pilot/v0.1/source/TD-P05.txt

Source location: Baron 4e, printed pp.88–89 (PDF 104–105); source/TD-P05.txt
Source question: Name those cards, and only those cards, that need to be turned over in order to determine whether the rule is true or false.

## Meaning items to mark
- m1 (concept): Four cards with a visible face and an unknown hidden face of the other type.
- m2 (rule): The conditional vowel → even (not its converse, not a biconditional).
- m3 (rule): A card is needed iff some hidden value could falsify the rule.
- m4 (conclusion): A and 7 must be turned; K and 4 need not be.
- m5 (qualification): Most subjects answer A only, or A and 4; very few answer A and 7 — reported finding.
- m6 (unknown): The hidden faces and the rule's truth are unknown.

## Must not be added
- actual hidden faces
- a claim the rule is true or false

## Translation X

1. **Situation.** Three **nominal** dimensions, each with two labels: n2 (n3/n4), n5 (n6/n7), n8 (n9/n10). Four scalar bindings hold the two possible values of n2 (n11=n3, n12=n4) and the two possible values of n5 (n13=n6, n14=n7).

2. **Question or decision.** A helper decision (n15, no options of its own) defines four Boolean conditions (n17–n20). Four further closed decisions (n21, n25, n26, n27) each offer the same two options keyed to dimension n8 (n22 = label n9, n23 = label n10), each resolving by testing exactly one of those four conditions.

3. **Reasoning.** Each condition has the shape "(a candidate value equals a fixed reference) AND NOT (some other pairing is equal)," disjoined over two such clauses — testing whether a candidate value together with a mismatched counterpart falsifies an implied pairing. Working the nominal equalities through: n17 (candidate n11=n3) comes out true; n18 (candidate n12=n4) comes out false; n19 (candidate n13=n6) comes out false; n20 (candidate n14=n7) comes out true. Each of the four decisions chooses n22 if its condition is true, otherwise falls to n23.

4. **Conclusions.** Resolving n21 (tests n17=true) selects n22. Resolving n25 (tests n18=false) selects n23. Resolving n26 (tests n19=false) selects n23. Resolving n27 (tests n20=true) selects n22. All four resolutions succeed cleanly with policy status "reported."

5. **Qualifications.** All four policies are attributed as "reported" from a cited but opaque source, not authored hypotheses. The four decisions, sharing one rule id (n24), read as parallel probes of the same logical pattern under four different candidate inputs, not four independent real-world choices.

6. **Could not interpret.** What n2, n5 and n8 actually measure, what their labels mean, and why this particular falsification-style pattern is tested four times over, cannot be recovered from the anonymized tokens.


## Translation Y

1. **Situation**

Four playing cards are described through two nominal dimensions: "letter" (vowel/consonant) and "parity" (even/odd). Card A shows a vowel, card K shows a consonant, card 4 shows an even number, card 7 shows an odd number. A separate "hidden-faces" decision frames the underlying question: which cards' hidden (unseen) faces could show a state that would violate the rule "vowel implies even" (Baron 4e p.88, citing Wason 1968) — quoted question: "Name those cards, and only those cards, that need to be turned over in order to determine whether the rule is true or false."

2. **Question or decision**

Four separate closed decisions ask, card by card, whether to turn it over: card-a, card-k, card-4, card-7, each with options "yes" (turn) and "no" (leave).

3. **Reasoning**

hidden-faces defines a could-violate flag per card, built from comparisons between each card's stipulated visible face and "vowel"/"even," plus negated equality checks. For A (vowel) and K (consonant) the flag depends on whether the visible letter equals vowel; for 4 (even) and 7 (odd) it depends on whether the visible number equals even. Each card's own decision then applies one reported rule, "could-falsify" (Baron p.89: "turn a card only if some hidden face could falsify the rule"): if the card's could-violate flag evaluates true, choose "yes"; otherwise choose "no."

4. **Conclusions**

All four decisions resolve. Card A's flag evaluates true, so turn-a resolves to "yes" (turn). Card K's flag evaluates false, so turn-k resolves to "no" (leave). Card 4's flag evaluates false, so turn-4 resolves to "no" (leave). Card 7's flag evaluates true, so turn-7 resolves to "yes" (turn). No query failed.

5. **Qualifications**

Each of the four policies is attributed as "reported," sourced to Baron p.89, not independently verified by the program. The overarching hidden-faces decision itself carries an explicit "unknown" policy, with the stated basis that hidden faces are not observed and the rule's truth stays unknown — distinguishing the (unresolved) truth of the rule itself from the (resolved) question of which cards to turn.

6. **Could not interpret**

The could-violate definitions are written as disjunctions comparing certain values against themselves (for example, comparing "parity even" to "parity even"), rather than testing the actual hidden dimension as unknown. The computed outcomes are clear, but why the formulas are built this particular way, rather than testing an explicit unknown hidden value, is not explained in the program.

