1. **Situation.** Two dimensions are declared: one named literally "distance" (a **ratio** quantity, unit token n2, scale 1/offset 0 — the only identifier in this case not anonymized), and a **nominal** dimension n3 with two labels (n4, n5). Two distance values are bound: a known distance of 10 units (n6), and a distance whose magnitude is unrecorded (n7, value "?"). Three decisions are declared. n8 (subject "s3") has two person entities (n9, n10). n12 (subject "s8") cites a sourced question and re-declares two person entities also called n9/n10 (its own local namespace, same short descriptions as n8's). n18 (subject "s13") has no entities or content at all — just an empty, open alternative set.

2. **Question or decision.** n8 offers a closed choice between nominal labels n4 and n5 directly. n12 offers an open choice between two undefined options (n16, n17). n18 offers nothing to choose from.

3. **Reasoning.** A definition (n15) inside n12 states "is the unknown distance (n7) at most the known 10-unit distance (n6)" — but it is never evaluated by any rule, since all three decisions carry `policy unknown`. Two contexts on n8 record that both people "selected" label n4 at time n11. Two contexts on n12 record that both people "desire" that the <= comparison (n15) hold.

4. **Conclusions.** Resolving n12 and n18 both return "unresolved," reason "No source-grounded resolver is supplied" — deliberate, since their policies supply no rules. The contexts query on n8 confirms both people selected n4 at time n11. The alternatives query on n12 confirms its two options are contentless placeholders.

5. **Qualifications.** "Selected" is a reported past fact, not this decision's own resolution. "Desires" reports what the people want, not the actual (unknown) distance. n12's cited question is not itself an executable policy.

6. **Could not interpret.** The unit and the two nominal labels (n4/n5), the people's roles, and every quoted string remain opaque; only the dimension name "distance" survived anonymization.
