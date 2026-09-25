# case-07

## Source passage files (read the part relevant to this case)
- /home/norman/work/paper-copilot/decision-dsl/design/evaluation-pilot/v0.1/source/TD-P195.txt

Source location: Baron 4e, printed p.173 (PDF 189); source/TD-P195.txt
Source question: If you could do only one of these tests, which would it be? Why?

## Meaning items to mark
- m1 (concept): Two mutually exclusive, exhaustive diseases with priors .8 and .2.
- m2 (relation): Each test's positive rate conditional on each disease (tetherscopy .9/.2; smear .9 for Elks/.1 for Chamber).
- m3 (rule): Tests are compared by their informativeness for the diagnosis, not by whether they target the favored hypothesis.
- m4 (conclusion): The smear is the better single test.
- m5 (qualification): Many subjects chose tetherscopy because it answers yes if the favored hypothesis is true (congruence heuristic) — a reported finding, attributed to Baron, Beattie and Hershey (1988).
- m6 (qualification): Only one test may be done.

## Must not be added
- test costs
- treatment utilities
- a claim that tetherscopy is useless

## Translation X

1. **Situation.** A **nominal** dimension n2 (labels n3/n4); a **nominal** dimension literally named "test" (labels n5/n6); a **measured** dimension n7, bounded [0,1], in a unit literally named "proportion," with five stated readings (1, 0.9, 0.2, 0.9, 0.1). A decision (n14) cites a question, names one person entity (n16), and declares a two-outcome **distribution** over n2 with probabilities 4/5 and 1/5.

2. **Question or decision.** The decision offers a closed choice between "test"'s two labels, meant to be resolved by comparing a computed gap against one of the proportion readings.

3. **Reasoning.** A gap between readings 1 and 0.9 is computed as 0.1 (the measured account's absolute-difference operation). The decision's rule then tries to compare that gap against the 0.2 reading to pick between its two options.

4. **Conclusions.** That comparison — and, downstream, the whole resolution — fails with status "invalid," reason "Expected value, received difference": a gap result is difference-typed, not value-typed, so it cannot be fed into a plain comparison; the decision cannot be resolved. Independently, the query for the probability the distribution assigns to n2's first label succeeds, returning 0.8 (matching the declared 4/5 mass). A further query asking for something called "condition" on this decision fails as "unsupported," since decisions offer no such operation.

5. **Qualifications.** The 4/5-vs-1/5 distribution is an authored, exhaustive, exact split, not itself an observation. The proportion readings are measured (interval-only) quantities, supporting comparison but not ratio arithmetic.

6. **Could not interpret.** What n2's two outcomes, "test"'s two outcomes, and the five proportion readings represent cannot be recovered; the file reads as much like a demonstration of a type error (difference vs. value) and an unsupported operation as a model of any particular scenario.


## Translation Y

1. **Situation**

A decision concerns choosing one of two diagnostic tests — "tetherscopy" or "smear" — to distinguish between two diseases, "chamber" and "elks," for a patient. A "rate" dimension (0 to 1, proportion) holds test-accuracy figures: tetherscopy is positive 9/10 of the time if the patient has chamber, and 1/5 of the time if not; smear is positive 9/10 of the time if the patient has elks, and 1/10 of the time if not. A prior distribution over disease is declared: chamber 4/5, elks 1/5. The cited source question is "If you could do only one of these tests, which would it be? Why?" (Baron 4e p.173).

2. **Question or decision**

One closed decision, "which-test," offers "do-tetherscopy" and "do-smear."

3. **Reasoning**

A value "smear-neg-if-elks" is computed as the gap between "certain" (1) and "smear-pos-if-elks" (9/10), giving 0.1 — the rate of a negative smear result when the patient actually has elks. The policy (reported, Baron p.173: "read a negative smear as indicating Chamber; its false-positive rate is 10% versus 20% for tetherscopy") tries to choose "do-smear" when this 0.1 figure compares less than tetherscopy's false-positive rate for non-chamber patients (1/5); otherwise "do-tetherscopy."

4. **Conclusions**

Two queries fail outright. "false-positive-order" (the direct comparison of smear-neg-if-elks to teth-pos-if-not-chamber) and "chosen-test" (resolving which-test, which performs the same comparison inside its policy rule) both return status "invalid," reason "Expected value, received difference" — smear-neg-if-elks carries a "difference" role (from the gap operation) rather than a plain value, so the compare operation rejects it, and the decision cannot resolve to either option. "accuracy-by-test" also fails: status "unsupported," reason "condition is not licensed by which-test" — "condition" is not an operation this decision supports. Two queries do succeed: "reframed-smear-false-positive" returns 0.1, and "prior-chamber" returns 0.8, the declared prior probability of chamber.

5. **Qualifications**

The policy is attributed as "reported," sourced to Baron p.173. All rate figures are stipulated, not observed; the patient entity is declared but never used computationally.

6. **Could not interpret**

Why smear-neg-if-elks is built via "gap" (producing a difference-typed result) rather than as a plain value is not stated, and this is what causes the downstream comparison and resolution failures.

