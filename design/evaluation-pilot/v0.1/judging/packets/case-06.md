# case-06

## Source passage files (read the part relevant to this case)
- /home/norman/work/paper-copilot/decision-dsl/design/evaluation-pilot/v0.1/source/TD-P12.txt

Source location: Baron 4e, printed pp.498–499 (PDF 514–515); source/TD-P12.txt
Source question: None

## Meaning items to mark
- m1 (concept): A ladder of measures with decreasing risk levels.
- m2 (relation): Marginal cost of each further point rises (money and added risks).
- m3 (rule): Expected benefit of a reduction is Δprobability × D, the same per point anywhere.
- m4 (rule): Stop when marginal cost exceeds marginal benefit.
- m5 (unknown): D and the costs are not given, so no stopping point is determined.

## Must not be added
- a value for D
- costs for measures
- a recommended measure

## Translation X

1. **Situation.** An **affine** dimension n2 (unit n3) carries a long run of declared positions — 20, 5, 3, 2, 1, 0.1, 20, 19, a position literally named "one" (=1), and 0 — most of which are declared but never used again. A **ratio** dimension n7 (unit n8) has two values, both explicitly unknown ("?"). A **nominal** dimension n4 has two labels (n5/n6).

2. **Question or decision.** A single closed decision (n22) chooses between n4's two labels, based on comparing the two unknown ratio quantities.

3. **Reasoning.** Two affine differences are computed — difference(20,19)=1, and difference("one"=1, 0)=1 — then directly compared. The decision's single rule separately tests whether its first unknown ratio value is greater than its second.

4. **Conclusions.** Comparing the two differences returns "equal" — both equal 1 regardless of where on the scale they were taken, illustrating that affine differences ignore absolute position. The decision itself, however, resolves as "unresolved," with the stated reason that an earlier guard is unresolved: because both ratio inputs to its rule are unknown, the comparison cannot be judged true or false, so neither the rule nor its fallback is ever selected.

5. **Qualifications.** The affine constants (20, 5, 3, 2, 1, 0.1, etc.) and the value literally named "one" are declared but structurally idle — they never feed into any query or decision, so their role is illustrative rather than load-bearing. The decision's policy is attributed as "reported."

6. **Could not interpret.** The subject matter of the affine scale, the purpose of the idle constants, what the two unknown ratio quantities were meant to represent, and the two nominal labels are all unrecoverable from the anonymized tokens.


## Translation Y

1. **Situation**

A sequence of burglary-precaution measures is bound to a "risk" dimension (annual chance of burglary, in percentage points): unlocked (20), locked (5), double-lock (3), alarm (2), weapon-or-sign (1), guard (1/10). Two additional pairs, twenty/nineteen and one/zero, are bound purely to construct two marginal "step" comparisons. A "disvalue" dimension (a single disutility unit covering costs, added dangers, and burglary risk) underlies "next-cost" and "next-benefit," both left unspecified (?).

2. **Question or decision**

One closed decision, "precaution," asks whether to buy the next precaution or stop, with options "buy-next" and "stop."

3. **Reasoning**

"step-high" is the difference between 20 and 19 points; "step-low" is the difference between 1 and 0 points — both one-percentage-point reductions, compared directly. The precaution decision applies one reported rule (Baron p.499: "stop when the cost of the next percent exceeds its reduction in expected disutility"): stop if next-cost compares greater than next-benefit, otherwise buy-next. Both next-cost and next-benefit are unspecified (?) rather than given numeric values.

4. **Conclusions**

"steps-equal" succeeds and returns "equal" — the two one-point risk reductions (20→19 and 1→0) are the same size. "next-step" (resolve precaution) comes back "unresolved": the too-costly guard's comparison of next-cost to next-benefit returns judgment status "unknown" (since both operands are unspecified), and per the resolution rule an unknown guard stops resolution before reaching "otherwise" — so the decision is left open, not chosen either way.

5. **Qualifications**

The precaution policy is attributed as "reported," sourced to Baron p.499, not verified independently. The list of six precaution levels (unlocked through guard) and the two step-comparison pairs are all stipulated bind values, not observations.

6. **Could not interpret**

The six-item precaution list (unlocked, locked, double-lock, alarm, weapon-or-sign, guard) is declared but never referenced by any query or by the precaution decision's policy — its relationship to "the next precaution" being weighed is stated only in the subject text, not connected through any calculation. Why next-cost and next-benefit are left unspecified rather than tied to a specific step in that list is not stated.

