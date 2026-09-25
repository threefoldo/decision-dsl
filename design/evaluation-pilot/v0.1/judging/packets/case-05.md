# case-05

## Source passage files (read the part relevant to this case)
- /home/norman/work/paper-copilot/decision-dsl/design/evaluation-pilot/v0.1/source/TD-P08.txt

Source location: Baron 4e, printed pp.178–180 (PDF 194–196), Tables 7.2–7.3; source/TD-P08.txt
Source question: If the Z ray were the only test you could do, should you do it? Why, or why not?

## Meaning items to mark
- m1 (concept): Joint counts of test result and disease for 100 patients (both tables).
- m2 (rule): Treat the patient if umphitis is more likely than not (from equal error harms).
- m3 (relation): Test value is the expected utility with the test minus without it, deciding the action for each result before seeing it.
- m4 (conclusion): Table 7.2 test is worthless for deciding treatment (value 0).
- m5 (conclusion): Table 7.3 test is worth .1 (10 more correct per 100).
- m6 (qualification): Many subjects nevertheless wanted the test (information bias) — reported finding.
- m7 (qualification): Values are gross of any test cost.

## Must not be added
- a specific test cost
- a recommendation about real medical tests

## Translation X

1. **Situation**

The program compares outcomes "with" and "without" a diagnostic test (referred to only as "Z ray") for a condition called "umphitis," across two tables of data ("table two" and "table three"). Dimensions: "chance" (probability of umphitis, 0 to 1), "correct" (expected proportion of correct treatment decisions, utility 1 correct, 0 incorrect), "patients" (count in a table of 100), and "action" (treat/withhold). A decision threshold of 1/2 probability is bound. In table two, 50 of 100 patients tested negative; after a negative result the chance of umphitis is bound to 3/5. In table three, after a negative result the chance is bound to 2/5.

2. **Question or decision**

Two closed decisions ask whether to treat or withhold treatment after a negative test result: one for table two, one for table three, each with options "give" (treat) and "skip" (withhold).

3. **Reasoning**

Table two's negative-result share is computed as 50/100 (ratio) = 0.5, then used to interpolate an expected "with-test" correctness value between "correct if positive" (1) and "correct if negative" (3/5), weighted 0.5: 0.5×1 + 0.5×0.6 = 0.8. Table three's "with-test" correctness is interpolated the same way but with a fixed weight of 1/2 rather than a computed share (no negative-count binding exists for table three). Each treat/withhold decision applies a reported rule (Baron p.179: "equal error harms; treat the more likely state"): treat if the post-test chance of umphitis is greater than the 1/2 threshold, otherwise withhold.

4. **Conclusions**

Table two: chance after negative (0.6) exceeds the threshold, so the decision resolves to "give" (treat); expected correctness with test is 0.8, identical to without-test (0.8), so the computed value of testing (the difference) is 0. Table three: chance after negative (0.4) is below the threshold, so the decision resolves to "skip" (withhold); expected correctness with test is 0.8 versus 0.7 without, so the computed value of testing is 0.1. No query failed.

5. **Qualifications**

Both treat/withhold policies are attributed as "reported," sourced to Baron p.179, not verified by the program. All figures are stipulated bind values, presumably drawn from the source's tables, not observations of an actual patient.

6. **Could not interpret**

Table three's interpolation weight (1/2) is written as a literal number rather than a computed share like table two's, and no binding parallel to "t72-negative-count" exists for table three; the program does not state why the two tables are computed differently in this respect.


## Translation Y

1. **Situation.** Four dimensions: n2 is **measured** (interval-scale, not ratio), bounded [0,1], in a unit literally named "probability"; n3 is **affine** (unit n4); n5 is **ratio** (unit n6); n7 is **nominal** (labels n8/n9). Stated values include two probability-like readings (0.6 and 0.4) and a reference midpoint (0.5); two ratio amounts (100 and 50 of unit n6); and several affine positions (0.8, 1, 0.6, 0.7, 1, 0.6).

2. **Question or decision.** Two structurally identical decisions each choose between n7's two nominal outcomes, depending on whether a probability-like reading exceeds the 0.5 reference.

3. **Reasoning.** A ratio of 50/100 = 0.5 is computed and used as an interpolation weight between affine positions 1 and 0.6, giving 0.8. Separately, a fixed weight of 1/2 interpolates between another pair of affine positions (1 and 0.6), also giving 0.8. The first decision's rule compares reading 0.6 to the 0.5 reference (greater → chooses its first option); the second compares reading 0.4 to 0.5 (not greater → falls to its second option).

4. **Conclusions.** Both decisions resolve cleanly. The ratio-weighted interpolation (0.8) matches its comparison reference exactly (difference 0), while the fixed-weight interpolation (0.8) differs from its own reference (0.7) by 0.1.

5. **Qualifications.** The "probability" values sit on a measured (interval) account, which licenses comparison but not ratio arithmetic — here they function purely as thresholds, not as real probability calculus. Both policies are attributed as "reported," from a cited but opaque source.

6. **Could not interpret.** What the affine positions, the ratio amounts, and the two nominal outcomes represent cannot be recovered; only the arithmetic mechanics and their numeric results are visible from the structure.

