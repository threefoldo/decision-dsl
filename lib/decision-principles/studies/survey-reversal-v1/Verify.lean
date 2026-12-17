import DecisionPrinciples.V2.SurveyReversal

/-!
# Formal Verification & Axiom Audit for Survey Reversal v1 (`DecisionPrinciples.V2.SurveyReversal`)

Verifies directly in Lean 4 (zero `sorry`, zero custom axioms):
1. Axiom audit of all core theorems including `witness_sound` and `derivedLibrary_conservative`.
2. Positive check on the 25 domain-free core rules and a verified multi-step shortcut rule.
3. Negative `#guard` checks confirming rejection of unsafe rules, domain nouns,
   fake/underivable shortcut rules, 1-step trivial shortcuts, answer laundering, and
   contradictory world KBs.
-/
open DecisionDSL.V2.SurveyReversal

namespace SurveyReversalVerify

/-! ## 1. Axiom Audit (Zero `sorry`, Zero Custom Axioms) -/

#print axioms coreRules_count
#print axioms coreRules_no_hyp
#print axioms coreRules_wellFormed
#print axioms kbWellFormed_no_contradiction
#print axioms derive_preserves_arity
#print axioms derive_preserves_seed
#print axioms no_silent_hypothesis
#print axioms witness_sound
#print axioms derivedLibrary_conservative

/-! ## 2. Positive Checks -/

#guard rulesWellFormed coreRules == true
#guard coreRules.length == 25

/-- A genuine 5-step domain-free shortcut rule derived automatically from `coreRules`:
    balanced tension between a supporting fact and straining fact on a 3-point scale => opt_2. -/
private def validShortcutBalanced3 : Rule := {
  id := "d_balanced_3_shortcut",
  layer := .derived,
  summary := "Directly derive opt_2 on a 3-point item from balanced opposing KB signals.",
  premises := [
    ⟨"actor", ["?p"]⟩,
    ⟨"holds", ["?p", "?fp"]⟩,
    ⟨"supports_domain", ["?fp", "?d", "?rp"]⟩,
    ⟨"holds", ["?p", "?fn"]⟩,
    ⟨"strains_domain", ["?fn", "?d", "?rn"]⟩,
    ⟨"balanced_tradeoff", ["?p", "?d", "?rp", "?rn"]⟩,
    ⟨"item_scale", ["?d", "scale3"]⟩
  ],
  conclusions := [⟨"domain_appraisal", ["?p", "?d", "opt_2"]⟩]
}

#guard (synthesizeWitness coreRules validShortcutBalanced3).isSome == true
#guard match synthesizeWitness coreRules validShortcutBalanced3 with
       | some w => checkWitness coreRules validShortcutBalanced3 w && w.length == 5
       | none => false

/-! ## 3. Negative Checks: Reject Fake, Unsound, Trivial, or Domain-Polluted Rules -/

-- Fake rule NOT derivable from coreRules (leaps from supports_domain directly to opt_1 without top_reachable/primary)
private def badShortcutUnsound : Rule := {
  id := "bad_unsound",
  layer := .derived,
  premises := [
    ⟨"actor", ["?p"]⟩,
    ⟨"holds", ["?p", "?f"]⟩,
    ⟨"supports_domain", ["?f", "?d", "?r"]⟩,
    ⟨"item_scale", ["?d", "scale3"]⟩
  ],
  conclusions := [⟨"domain_appraisal", ["?p", "?d", "opt_1"]⟩]
}
#guard (synthesizeWitness coreRules badShortcutUnsound).isNone == true

-- Trivial 1-step copy of a core rule (must require >= 2 compressed steps)
private def badShortcutOneStep : Rule := {
  id := "bad_one_step",
  layer := .derived,
  premises := [
    ⟨"actor", ["?p"]⟩,
    ⟨"holds", ["?p", "?f"]⟩,
    ⟨"supports_domain", ["?f", "?d", "?r"]⟩
  ],
  conclusions := [⟨"domain_pos", ["?p", "?d", "?r"]⟩]
}
#guard (synthesizeWitness coreRules badShortcutOneStep).isNone == true

-- Domain noun smuggled into a rule
private def badRuleDomainNoun : Rule := {
  id := "bad_domain_noun",
  layer := .derived,
  premises := [⟨"holds", ["?p", "low_income"]⟩],
  conclusions := [⟨"domain_neg", ["?p", "satfin", "budget_strain"]⟩]
}
#guard ruleWellFormed badRuleDomainNoun == false

-- Contradictory world KB rejected
private def badKBContra : List Node := [
  { atom := ⟨"supports_domain", ["low_income", "satfin", "r1"]⟩, kind := .worldKnowledge, source := "t/1" },
  { atom := ⟨"strains_domain", ["low_income", "satfin", "r2"]⟩, kind := .worldKnowledge, source := "t/2" }
]
#guard kbWellFormed badKBContra == false

-- Answer laundering token rejected
#guard checkLaunderingFree ⟨"holds", ["P0997", "not_too_happy"]⟩ == false
#guard checkLaunderingFree ⟨"holds", ["P0997", "low_wage_pay_ceiling"]⟩ == true

end SurveyReversalVerify
