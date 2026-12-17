import DecisionPrinciples.V2.NarrativeGraph

/-!
# Formal Verification & Axiom Audit for DecisionDSL v2 (`DecisionPrinciples.V2`)

Verifies directly in Lean 4 (zero `sorry`, zero custom axioms):
1. Axiom audit of all 10 formal guarantees (rule well-formedness, KB non-contradiction,
   schema arity preservation, groundness preservation, phase cutoff isolation,
   seed preservation, and no silent hypotheses).
2. Compile-time `#guard` checks confirming that `rulesWellFormed` and `kbWellFormed`
   reject every class of unsafe rule or contradictory/corrupt KB entry.
-/
open DecisionDSL.V2.NarrativeGraph

namespace NarrativeGraphV2Verify

/-! ## 1. Axiom Audit (Zero `sorry`, Zero Custom Axioms) -/

#print axioms universalRules_count
#print axioms universalRules_no_hyp
#print axioms universalRules_wellFormed
#print axioms kbWellFormed_no_contradiction
#print axioms derive_preserves_arity
#print axioms derive_preserves_ground
#print axioms after_excluded_from_before
#print axioms decision_excluded_from_before
#print axioms derive_preserves_seed
#print axioms no_silent_hypothesis
#print axioms interpret_assumptions_are_hypotheses
#print axioms interpret_bridges_replayable
#print axioms interpret_priorities_consistent
#print axioms interpretation_no_priority_cycles
#print axioms credited_event_of_connected_tag
#print axioms unopposed_root_is_scoped
#print axioms credited_requires_evidence
#print axioms generic_never_credited

/-! ## 2. Positive Check on the Canonical 18 Universal Rules -/

#guard rulesWellFormed universalRules == true
#guard universalRules.length == 18

/-! ## 3. Negative Checks: Lean Verifier Rejects Unsafe Rules -/

-- Unbound variable `?z` in conclusion violates range-restriction
private def badRuleUnbound : Rule := {
  id := "bad_unbound", layer := .derived, maxPhase := .before,
  premises := [⟨"actor", ["?p"]⟩],
  conclusions := [⟨"has_goal", ["?p", "?z"]⟩]
}
#guard ruleWellFormed badRuleUnbound == false

-- Arity mismatch: `pro_reason` requires 3 args, not 2
private def badRuleArity : Rule := {
  id := "bad_arity", layer := .derived, maxPhase := .before,
  premises := [⟨"actor", ["?p"]⟩, ⟨"option", ["?a"]⟩],
  conclusions := [⟨"pro_reason", ["?p", "?a"]⟩]
}
#guard ruleWellFormed badRuleArity == false

-- Domain literal `"Easter"` smuggled into a universal rule
private def badRuleDomainLiteral : Rule := {
  id := "bad_domain", layer := .commonSense, maxPhase := .before,
  premises := [⟨"occasion", ["Easter"]⟩],
  conclusions := [⟨"active_norm", ["Easter", "gather_with_family_in_person"]⟩]
}
#guard ruleWellFormed badRuleDomainLiteral == false

-- Phase leak: `.before` rule reading `.after` predicate `later_feeling`
private def badRulePhaseLeak : Rule := {
  id := "bad_phase", layer := .derived, maxPhase := .before,
  premises := [⟨"later_feeling", ["?p", "?f"]⟩, ⟨"option", ["?a"]⟩],
  conclusions := [⟨"pro_reason", ["?p", "?a", "?f"]⟩]
}
#guard ruleWellFormed badRulePhaseLeak == false

-- Self-loop rule: conclusion duplicates premise
private def badRuleSelfLoop : Rule := {
  id := "bad_loop", layer := .derived, maxPhase := .before,
  premises := [⟨"actor", ["?p"]⟩],
  conclusions := [⟨"actor", ["?p"]⟩]
}
#guard ruleWellFormed badRuleSelfLoop == false

-- Duplicate rule ID rejected at library level
#guard rulesWellFormed (universalRules ++ universalRules.take 1) == false

/-! ## 4. Negative Checks: Lean Verifier Rejects Corrupt or Contradictory KBs -/

private def kbContradiction : List Node := [
  { atom := ⟨"promotes", ["healthy_habit", "health"]⟩, kind := .worldKnowledge, phase := .before, source := "t/1" },
  { atom := ⟨"harms", ["healthy_habit", "health"]⟩, kind := .worldKnowledge, phase := .before, source := "t/2" }
]
#guard kbWellFormed kbContradiction == false

private def kbCycle : List Node := [
  { atom := ⟨"instance_of", ["A", "B"]⟩, kind := .worldKnowledge, phase := .before, source := "t/1" },
  { atom := ⟨"instance_of", ["B", "A"]⟩, kind := .worldKnowledge, phase := .before, source := "t/2" }
]
#guard kbWellFormed kbCycle == false

private def kbUnboundVar : List Node := [
  { atom := ⟨"promotes", ["?cat", "health"]⟩, kind := .worldKnowledge, phase := .before, source := "t/1" }
]
#guard kbWellFormed kbUnboundVar == false

private def kbWrongPhase : List Node := [
  { atom := ⟨"instance_of", ["no_regrets", "positive_feeling"]⟩, kind := .worldKnowledge, phase := .before, source := "t/1" }
]
#guard kbWellFormed kbWrongPhase == false

private def kbDuplicate : List Node := [
  { atom := ⟨"promotes", ["healthy_habit", "health"]⟩, kind := .worldKnowledge, phase := .before, source := "t/1" },
  { atom := ⟨"promotes", ["healthy_habit", "health"]⟩, kind := .worldKnowledge, phase := .before, source := "t/2" }
]
#guard kbWellFormed kbDuplicate == false

end NarrativeGraphV2Verify
