# case-02

## Source passage files (read the part relevant to this case)
- /home/norman/work/paper-copilot/decision-dsl/design/evaluation-pilot/v0.1/source/RWC-P45-ch05.txt
- /home/norman/work/paper-copilot/decision-dsl/design/evaluation-pilot/v0.1/source/RWC-P45-ch09.txt

Source location: Reasoning with Concepts ch.5 §5.6.3 (PDF 15–17, printed 77–79) and ch.9 §9.4; source/RWC-P45-ch05.txt, RWC-P45-ch09.txt
Source question: Which of the following statements is more probable: 1. Linda is a bank teller. 2. Linda is a feminist bank teller.

## Meaning items to mark
- m1 (concept): Linda's description.
- m2 (relation): The conjunction event is contained in the single event.
- m3 (conclusion): The conjunction cannot be more probable.
- m4 (qualification): Most participants rank the conjunction higher — reported finding.
- m5 (rule): The authors' explanation: completion of the representation by coherence/expectation, not a denial of probability.

## Must not be added
- numeric probabilities
- 'bank teller' read as 'non-feminist bank teller'
- a claim that the explanation is proven

## Translation X

1. **Situation.** Three **nominal** dimensions (n2, n5, n8), each with two labels. A domain (n11) joins all three into one joint-state space with a stated basis; a space (n12) over that domain supports finite-box regions. Two regions are defined: n13 constrains only n2 to its first label; n14 constrains both n2 (first label) and n5 (first label). A concept (n15) is built over dimensions n8 and n5, carrying one defeasible expectation rule (n16): when n8 has its first label, then n5 is expected to have its first label. An instance (n17) of that concept is declared with n8 observed at its first label but n5 left unknown ("?").

2. **Question or decision.** This file contains no `decision` block — it is a pure conceptual-model exercise. The three queries ask structural questions: is one region a subset of another, does an expectation rule fire, and what is a region's probability.

3. **Reasoning.** n14's box is n13's box plus an extra constraint, so n14 is a subset of n13 by construction. The expectation rule's trigger (n8 = its first label) holds for instance n17, so the rule is evaluated against n5's (unknown) actual value. A probability is then requested for region n14 relative to n13.

4. **Conclusions.** The subset query resolves "ok"/"subset." The expectation query resolves "ok"/"expected" — triggered but unconfirmed, since n5 was never observed. The probability query fails as "unsupported," reason "probability is not licensed by finite-region" — finite regions carry no probability structure to draw on.

5. **Qualifications.** The expectation is explicitly defeasible and warranted by a cited (but opaque) source, not a logical necessity; it stays merely "expected" because the relevant observation is missing, not because it was checked and passed.

6. **Could not interpret.** All dimension, label, domain, space, region and concept names, and every quoted string, remain opaque tokens; the subject matter this three-quality joint space represents cannot be recovered.


## Translation Y

1. **Situation**

The program declares three nominal dimensions — occupation (bank-teller/other-job), movement (active/not-active in the feminist movement), and activism (activist/non-activist) — combined into a "profile" domain and a "people" space of finite regions. Two regions are bound: "teller" (occupation = bank-teller) and "feminist-teller" (occupation = bank-teller AND movement = active). A concept "person-type" declares one expectation rule, "activist-feminist": when activism = activist, then movement = active, attributed as "the authors' proposed pattern completion" and explicitly marked "not a probability." An instance "linda" is bound with activism = activist and movement left unspecified (?), sourced to a description: "philosophy graduate, anti-nuclear demonstrations, social justice."

2. **Question or decision**

There is no decision block in this program — no subject, alternatives, or policy is declared. It runs three queries against the region and concept structures described above.

3. **Reasoning**

"conjunction-inside-single" checks whether feminist-teller is a subset of teller — since feminist-teller is built from teller's box with an added movement constraint, this is a set-containment check over the finite-box regions. "completion" applies the person-type concept's activist-feminist expectation rule to linda, checking whether her recorded activism (activist) triggers the expectation that movement = active. "probability-order" attempts to compute a probability-based ordering between feminist-teller and teller.

4. **Conclusions**

"conjunction-inside-single" succeeds: feminist-teller is confirmed a subset of teller, with no counterexample. "completion" succeeds with status "expected": the activist-feminist rule is triggered by linda's activism, yielding an expected movement value of "active," while her actual movement stays unknown (?), membership is explicitly "not-inferred," and probability is explicitly "unavailable." "probability-order" fails outright: status "unsupported," reason "probability is not licensed by finite-region" — the finite-region account behind these binds has no probability operation, so no probability comparison between feminist-teller and teller is produced.

5. **Qualifications**

The activist-feminist expectation is explicitly attributed as the authors' hypothesis ("Authors' proposed pattern completion, Gardenfors and Osta-Velez ch.5") and explicitly disclaimed as not a probability. The "expected" result for linda is a qualitative expectation only — not a confirmed observation, not an inferred membership, and carries no causal claim. The domain itself is flagged as a "bounded description of a person for this example," i.e., a deliberately narrow toy profile.

6. **Could not interpret**

Nothing in the program's own operators is left unexplained, but the deeper purpose of pairing a valid containment result with an unsupported probability request is not stated in the program itself.

