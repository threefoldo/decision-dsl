# case-01

## Source passage files (read the part relevant to this case)
- /home/norman/work/paper-copilot/decision-dsl/design/evaluation-pilot/v0.1/source/DQ-P01-ch04.txt

Source location: Decision Quality ch.4 (EPUB index_split_012.html), Figure 4.2; source/DQ-P01-ch04.txt
Source question: So what decision should we have focused on?

## Meaning items to mark
- m1 (concept): Initial narrow question (repaint/re-carpet) and its growth to a life question.
- m2 (concept): Agreed frame: living situation for 5–10 years; within 10 miles desirable, not required.
- m3 (relation): Decision hierarchy: givens / focus / deferred.
- m4 (qualification): Joint decision by consensus within three months — distinct from the 5–10-year horizon.
- m5 (rule): Aspirations outside their control (future home value) do not belong among givens.
- m6 (conclusion): The focus is the 5–10-year living situation; no final choice made.

## Must not be added
- a chosen house
- a budget
- a hard 10-mile limit

## Translation X

1. **Situation**

The program models a household through two people, Carl and Leitha, and three separate decisions. A dimension "distance" (miles) and a bound value "nearby" = 10 miles set a threshold for how close a next home must be to the current home; a second bound "next-home-distance" is left unspecified (?). A "stay-in-area" decision covers whether to stay in or leave the current area, over a horizon defined as "next five to ten years." A "living-situation" decision covers whether to remodel or move, to be decided "within three months." A third, "paint-colour," is open-ended, with no options given.

2. **Question or decision**

Three separate decision points are declared: stay-in-area (options: stay, leave), living-situation (open alternatives: remodel, move — both with unspecified answer content), and paint-colour (open, no options at all). The source-cited question attached to living-situation is "So what decision should we have focused on?" (Decision Quality ch.4).

3. **Reasoning**

living-situation defines "close-by" as whether next-home-distance is less than or equal to nearby (10 miles), but this comparison is never invoked by any policy or query — it is declared content only. The stay-in-area decision's context reports that both Carl and Leitha have already selected "stay" for the five-to-ten-year horizon. living-situation's context reports that both Carl and Leitha desire "close-by" (a next home within 10 miles). None of the three decisions carries an executable policy.

4. **Conclusions**

Query "given" confirms both Carl and Leitha are reported as having selected "stay" for the stated horizon. Query "focus" lists living-situation's two open alternatives (remodel, move), both with unspecified (?) answer content. Both resolve queries (living-situation, paint-colour) come back status "unresolved," with the stated reason "No source-grounded resolver is supplied" — each decision explicitly declares policy "unknown."

5. **Qualifications**

Carl's and Leitha's "stay" selections are reported context, not something the program derives or verifies. The stay-in-area policy is explicitly attributed as unknown because, per its basis, "how it was decided is not described." living-situation's unknown policy is attributed to the source having only set the frame, without making a house choice. paint-colour's policy is marked "deferred: may depend on which house."

6. **Could not interpret**

The "decide-by" time definition ("within three months") is declared in living-situation but never referenced by any context or policy. The "close-by" comparison is likewise defined but never evaluated by any rule or query, so its computed truth value (true/false/unknown) is never produced by this program.


## Translation Y

1. **Situation.** Two dimensions are declared: one named literally "distance" (a **ratio** quantity, unit token n2, scale 1/offset 0 — the only identifier in this case not anonymized), and a **nominal** dimension n3 with two labels (n4, n5). Two distance values are bound: a known distance of 10 units (n6), and a distance whose magnitude is unrecorded (n7, value "?"). Three decisions are declared. n8 (subject "s3") has two person entities (n9, n10). n12 (subject "s8") cites a sourced question and re-declares two person entities also called n9/n10 (its own local namespace, same short descriptions as n8's). n18 (subject "s13") has no entities or content at all — just an empty, open alternative set.

2. **Question or decision.** n8 offers a closed choice between nominal labels n4 and n5 directly. n12 offers an open choice between two undefined options (n16, n17). n18 offers nothing to choose from.

3. **Reasoning.** A definition (n15) inside n12 states "is the unknown distance (n7) at most the known 10-unit distance (n6)" — but it is never evaluated by any rule, since all three decisions carry `policy unknown`. Two contexts on n8 record that both people "selected" label n4 at time n11. Two contexts on n12 record that both people "desire" that the <= comparison (n15) hold.

4. **Conclusions.** Resolving n12 and n18 both return "unresolved," reason "No source-grounded resolver is supplied" — deliberate, since their policies supply no rules. The contexts query on n8 confirms both people selected n4 at time n11. The alternatives query on n12 confirms its two options are contentless placeholders.

5. **Qualifications.** "Selected" is a reported past fact, not this decision's own resolution. "Desires" reports what the people want, not the actual (unknown) distance. n12's cited question is not itself an executable policy.

6. **Could not interpret.** The unit and the two nominal labels (n4/n5), the people's roles, and every quoted string remain opaque; only the dimension name "distance" survived anonymization.

