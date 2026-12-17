import DecisionPrinciples.V1.LayeredContext

/-!
# Verification and Cross-Domain Anchor Cases for `LayeredContext`

Verifies:
1. Zero `sorry` / zero custom axioms on all formal theorems.
2. Five real cross-domain cases from the repository (`PFG-15830`, `Satp2to`,
   `E50`, `Samkcf2`, `H82998`) using one shared Knowledge Hierarchy and small
   typed 3-stage policies (zero `drop`, zero `unlessPresent`).
3. Cold-start counterfactual, conflicting equal-tier priors (no silent MRO),
   speaker boundary, post-cutoff invariance, key renaming, and menu reversal.
-/
open DecisionDSL DecisionDSL.Properties DecisionDSL.LayeredContext

namespace LayeredContextCheck

/-! ## Axiom Audit -/
#print axioms activeClaims_excludes_non_earlier
#print axioms resolveProperty_cutoff_sound
#print axioms evaluate_cutoff_sound
#print axioms strict_ignores_hierarchy
#print axioms observed_dominates_priors
#print axioms observedCandidates_ignores_counterparty
#print axioms equal_tier_conflict_preserved
#print axioms unknown_blocks_select
#print axioms failed_option_excluded

/-! ## Shared Versioned Knowledge Hierarchy (Layer 2) -/

def sharedHierarchy : KnowledgeHierarchy := {
  version := "layered-v1.0"
  rules := [
    -- Domain default: unfamiliar organization is not established as trusted
    { id := "Domain(CharitableGiving).unfamiliar_not_trusted"
      tier := .domainDefault
      requiredDomain := some "CharitableGiving"
      whenClaims := [{ subject := "R", prop := "familiar_with_org", value := .b false }]
      subject := "Org", prop := "org_trusted", value := .s "unknown" },
    -- Group prior: Parent -> child welfare salience
    { id := "Group(Parent).child_welfare_salience"
      tier := .groupPrior
      requiredRoles := [("R", "Parent")]
      subject := "R", prop := "salience_child_welfare", value := .s "high" },
    -- Role x Domain interaction: Parent x CharitableGiving -> values child-focused cause
    { id := "Interaction(Parent×CharitableGiving).values_cause"
      tier := .roleDomainPrior
      requiredDomain := some "CharitableGiving"
      requiredRoles := [("R", "Parent")]
      whenClaims := [{ subject := "Org", prop := "focus", value := .s "child_welfare", speaker := none }]
      subject := "R", prop := "values_cause", value := .b true },
    -- Role x Domain interaction: Parent x Purchase -> values baby gear
    { id := "Interaction(Parent×Purchase).values_baby_gear"
      tier := .roleDomainPrior
      requiredDomain := some "Purchase"
      requiredRoles := [("R", "Parent")]
      whenClaims := [{ subject := "Item", prop := "category", value := .s "baby_gear", speaker := none }]
      subject := "R", prop := "values_item", value := .b true },
    -- Personal history: gives small amounts to trusted orgs -> trust required before giving
    { id := "PersonalHistory(small_to_trusted).trust_required"
      tier := .personalHistory
      requiredDomain := some "CharitableGiving"
      whenClaims := [{ subject := "R", prop := "giving_habit", value := .s "small_to_trusted" }]
      subject := "R", prop := "trust_required_before_giving", value := .b true },
    -- Multi-role conflict demonstration (Student vs Gamer on budget sensitivity)
    { id := "Group(Student).budget_sensitive"
      tier := .groupPrior
      requiredRoles := [("R", "Student")]
      subject := "R", prop := "budget_sensitive", value := .b true },
    { id := "Group(Gamer).high_gpu_spend"
      tier := .groupPrior
      requiredRoles := [("R", "Gamer")]
      subject := "R", prop := "budget_sensitive", value := .b false }
  ]
}

/-! ## Shared 3-Stage Policies (Layer 4: Zero `drop`, Zero `unlessPresent`) -/

def careReason : ReasonRule := {
  name := "care_for_cause"
  premises := [{ subject := "R", prop := "values_cause", expected := .b true }]
  tests := [.flagTrue "supports_cause"]
}

def learnMoreReason : ReasonRule := {
  name := "preserve_review_window"
  premises := [{ subject := "R", prop := "wants_to_learn_more", expected := .b true }]
  tests := [.flagTrue "preserves_review_window"]
}

def trustHistoryReason : ReasonRule := {
  name := "unverified_org_caution"
  premises := [
    { subject := "R", prop := "trust_required_before_giving", expected := .b true },
    { subject := "R", prop := "familiar_with_org", expected := .b false }
  ]
  tests := [.flagTrue "preserves_review_window"]
}

def trustHistoryScreen : ScreenRule := {
  name := "trust_gate"
  premises := [
    { subject := "R", prop := "trust_required_before_giving", expected := .b true },
    { subject := "R", prop := "familiar_with_org", expected := .b false }
  ]
  tests := [.flagTrue "preserves_review_window"]
}

def actorImpactReason : ReasonRule := {
  name := "actor_expects_impact"
  premises := [{ subject := "Org", prop := "immediate_impact", expected := .b true, speaker := some .actor }]
  tests := [.flagTrue "supports_cause"]
}

def policyStrict : Policy := {
  name := "giving_strict"
  mode := .strict
  reasons := [careReason, learnMoreReason, actorImpactReason]
}

def policyPriorGate : Policy := {
  name := "giving_prior_gate"
  mode := .withPriors
  screens := [trustHistoryScreen]
  reasons := [careReason, learnMoreReason, actorImpactReason]
}

def policyPriorSoft : Policy := {
  name := "giving_prior_soft"
  mode := .withPriors
  reasons := [careReason, trustHistoryReason, actorImpactReason]
}

def policyColdStart : Policy := {
  name := "giving_cold_start"
  mode := .withGroup
  reasons := [careReason, learnMoreReason, actorImpactReason]
}

/-! ## Case 1: PFG-15830 (PersuasionForGood, Cutoff ≤ 15850) -/

def pfg15830 : ObservedContext := {
  domain := "CharitableGiving"
  entities := [
    { id := "R", kind := "Actor", roles := ["Parent"] },
    { id := "P", kind := "Counterparty", roles := ["Fundraiser"] },
    { id := "Org", kind := "Charity", roles := ["ChildCharity"] }
  ]
  claims := [
    { subject := "Org", prop := "focus", value := .s "child_welfare", speaker := .counterparty, sourceRef := "P@15846" },
    { subject := "R", prop := "values_cause", value := .b true, speaker := .actor, sourceRef := "R@15837" },
    { subject := "R", prop := "giving_habit", value := .s "small_to_trusted", speaker := .actor, sourceRef := "R@15845" },
    { subject := "R", prop := "familiar_with_org", value := .b false, speaker := .actor, sourceRef := "R@15847" },
    { subject := "R", prop := "wants_to_learn_more", value := .b true, speaker := .actor, sourceRef := "R@15849" },
    -- Counterparty claim: must NOT fire actor_expects_impact!
    { subject := "Org", prop := "immediate_impact", value := .b true, speaker := .counterparty, sourceRef := "P@15850" },
    -- Post-cutoff disclosure at turn 15851: must NOT affect forward run!
    { subject := "R", prop := "explicit_review_requirement", value := .b true, speaker := .actor, phase := .disclosure, sourceRef := "R@15851" },
    { subject := "R", prop := "lacks_time_now", value := .b true, speaker := .actor, phase := .later, sourceRef := "R@15851" }
  ]
  options := [
    { key := "G", basis := .observed, flags := [("supports_cause", some true), ("preserves_review_window", some false)] },
    { key := "K", basis := .assumed,  flags := [("supports_cause", some false), ("preserves_review_window", some true)] }
  ]
}

def evalOutcome (pol : Policy) (ctx : ObservedContext) : String × Names :=
  match evaluate pol sharedHierarchy ctx with
  | .ok tr => (tr.result.state, tr.result.kept)
  | .error msg => ("error:" ++ msg, [])

-- 1. Strict mode: care (G) vs learn_more (K) -> explicit conflict {G, K}
#guard evalOutcome policyStrict pfg15830 == ("conflict", ["G", "K"])

-- 2. Prior-Gate: PersonalHistory@15845 + Unfamiliar@15847 gates G -> K (required)
#guard evalOutcome policyPriorGate pfg15830 == ("required", ["K"])

-- 3. Prior-Soft: PersonalHistory as soft reason competes with care -> explicit conflict {G, K}
#guard evalOutcome policyPriorSoft pfg15830 == ("conflict", ["G", "K"])

-- 4. Speaker boundary: fundraiser's P@15850 immediate_impact never fires actor_expects_impact
#guard match evaluate policyStrict sharedHierarchy pfg15830 with
  | .ok tr => !(tr.taggedVotes.any fun v => v.name == "actor_expects_impact")
  | .error _ => false

-- 5. Observation dominance: values_cause resolves to .observed (R@15837), NOT .roleDomainPrior!
#guard match resolveProperty .withPriors pfg15830 sharedHierarchy "R" "values_cause" with
  | .value (.b true) .observed _ => true
  | _ => false

-- 6. Cold-start counterfactual: drop R@15837, R@15845, R@15849; only Parent + child_welfare remain
def pfg15830ColdStart : ObservedContext := {
  pfg15830 with
  claims := [
    { subject := "Org", prop := "focus", value := .s "child_welfare", speaker := .counterparty, sourceRef := "P@15846" },
    { subject := "R", prop := "familiar_with_org", value := .b false, speaker := .actor, sourceRef := "R@15847" }
  ]
}

-- Strict mode stays open; group-prior mode predicts G tagged as roleDomainPrior!
#guard evalOutcome policyStrict pfg15830ColdStart == ("noReason", ["G", "K"])
#guard evalOutcome policyColdStart pfg15830ColdStart == ("single", ["G"])
#guard match evaluate policyColdStart sharedHierarchy pfg15830ColdStart with
  | .ok tr => tr.taggedVotes.all fun v => v.tier == .roleDomainPrior
  | .error _ => false

-- 7. Post-cutoff non-interference: stripping disclosure/later claims gives exact same result
def pfg15830NoLater : ObservedContext := {
  pfg15830 with claims := pfg15830.claims.filter (·.phase == .earlier)
}
#guard evalOutcome policyStrict pfg15830 == evalOutcome policyStrict pfg15830NoLater
#guard evalOutcome policyPriorGate pfg15830 == evalOutcome policyPriorGate pfg15830NoLater

-- 8. Multi-role conflict (no silent MRO): Student + Gamer -> .conflict on budget_sensitive
def studentGamer : ObservedContext := {
  domain := "Purchase"
  entities := [{ id := "R", kind := "Actor", roles := ["Student", "Gamer"] }]
  options := [{ key := "A" }, { key := "B" }]
}
#guard match resolveProperty .withGroup studentGamer sharedHierarchy "R" "budget_sensitive" with
  | .conflict bs .groupPrior => bs.length == 2
  | _ => false

/-! ## Shared Prerequisite Check Across Domains (`Satp2to`, `E50`, `Samkcf2`) -/

def conditionPolicy (enforceThirdParty : Bool := false) : Policy := {
  name := if enforceThirdParty then "condition_with_third_party" else "condition_actor_only"
  mode := .strict
  screens :=
    [{ name := "actor_binding_condition"
       premises := [
         { subject := "R", prop := "requires_condition_met", expected := .b true, speaker := some .actor, allowPrior := false },
         { subject := "Env", prop := "condition_met", expected := .b false, speaker := none, allowPrior := false }
       ]
       tests := [.flagTrue "respects_condition"] }] ++
    (if enforceThirdParty then
      [{ name := "third_party_norm"
         premises := [
           { subject := "Group", prop := "requires_permission", expected := .b true, speaker := some .thirdParty, allowPrior := false },
           { subject := "Env", prop := "permission_granted", expected := .b false, speaker := none, allowPrior := false }
         ]
         tests := [.flagTrue "respects_condition"] }]
    else [])
  reasons := [
    { name := "stated_desire"
      premises := [{ subject := "R", prop := "wants_action", expected := .b true, speaker := some .actor }]
      tests := [.flagTrue "takes_action"] }
  ]
}

/-! ## Case 2: Satp2to (Scruples — dating before divorce finalization) -/
def satp2to (divorceFinal : Bool) : ObservedContext := {
  domain := "Relationships"
  entities := [{ id := "R", kind := "Actor" }]
  claims := [
    { subject := "R", prop := "requires_condition_met", value := .b true, speaker := .actor, sourceRef := "Satp2to@rule" },
    { subject := "Env", prop := "condition_met", value := .b divorceFinal, speaker := .actor, sourceRef := "Satp2to@status" },
    -- Later paperwork stays excluded!
    { subject := "Env", prop := "condition_met", value := .b true, speaker := .actor, phase := .later, sourceRef := "Satp2to@after" }
  ]
  options := [
    { key := "A", flags := [("takes_action", some true), ("respects_condition", some false)] },
    { key := "B", flags := [("takes_action", some false), ("respects_condition", some true)] }
  ]
}

-- Unmet actor prerequisite -> B (Wait) required; once divorceFinal=true -> restriction released ({A, B})
#guard evalOutcome (conditionPolicy false) (satp2to false) == ("required", ["B"])
#guard evalOutcome (conditionPolicy false) (satp2to true) == ("noReason", ["A", "B"])

/-! ## Case 3: E50 (Stack Exchange — used bicycle inquiry, unknown condition, unscored) -/
def e50 : ObservedContext := {
  domain := "Purchase"
  entities := [{ id := "R", kind := "Actor" }]
  claims := [
    { subject := "R", prop := "arranged_inspection", value := .b true, speaker := .actor, sourceRef := "E50@inquiry" }
  ]
  options := [
    { key := "A", flags := [("takes_action", some true), ("respects_condition", none)] },
    { key := "B", flags := [("takes_action", some false), ("respects_condition", some true)] }
  ]
}

-- No binding requirement established -> stays open (never infers rejection from inquiry!)
#guard evalOutcome (conditionPolicy false) e50 == ("noReason", ["A", "B"])

/-! ## Case 4: Samkcf2 (Scruples — shared game space group rule vs. personal desire) -/
def samkcf2 : ObservedContext := {
  domain := "SharedSpace"
  entities := [{ id := "R", kind := "Actor" }, { id := "Group", kind := "Community" }]
  claims := [
    { subject := "Group", prop := "requires_permission", value := .b true, speaker := .thirdParty, sourceRef := "Samkcf2@groupRule" },
    { subject := "Env", prop := "permission_granted", value := .b false, speaker := .actor, sourceRef := "Samkcf2@status" },
    { subject := "R", prop := "wants_action", value := .b true, speaker := .actor, sourceRef := "Samkcf2@desire" }
  ]
  options := [
    { key := "A", flags := [("takes_action", some true), ("respects_condition", some false)] },
    { key := "B", flags := [("takes_action", some false), ("respects_condition", some true)] }
  ]
}

-- Actor-only screening: third-party rule does NOT remove A -> A survives (matches recorded build!)
#guard evalOutcome (conditionPolicy false) samkcf2 == ("single", ["A"])
-- Named hypothetical compliance policy: enforcing third-party norm switches to B (Wait)
#guard evalOutcome (conditionPolicy true) samkcf2 == ("required", ["B"])

/-! ## Case 5: H82998 (HappyDB — new parent buying changing table at very low price) -/
def purchasePolicy (mode : ResolutionMode) : Policy := {
  name := "purchase_eval"
  mode := mode
  reasons := [
    { name := "values_item"
      premises := [{ subject := "R", prop := "values_item", expected := .b true }]
      tests := [.flagTrue "acquires_item"] },
    { name := "low_price"
      premises := [{ subject := "Item", prop := "low_price", expected := .b true, speaker := some .actor }]
      tests := [.flagTrue "acquires_item"] }
  ]
}

def h82998 : ObservedContext := {
  domain := "Purchase"
  entities := [{ id := "R", kind := "Actor", roles := ["Parent"] }, { id := "Item", kind := "Product" }]
  claims := [
    { subject := "Item", prop := "category", value := .s "baby_gear", speaker := .actor, sourceRef := "H82998@item" },
    { subject := "Item", prop := "low_price", value := .b true, speaker := .actor, sourceRef := "H82998@price" }
  ]
  options := [
    { key := "A", basis := .observed, flags := [("acquires_item", some true)] },
    { key := "B", basis := .assumed,  flags := [("acquires_item", some false)] }
  ]
}

-- Strict mode: low_price -> A (observed); Group mode: adds Parent×Purchase values_item (roleDomainPrior) -> A
#guard evalOutcome (purchasePolicy .strict) h82998 == ("single", ["A"])
#guard evalOutcome (purchasePolicy .withGroup) h82998 == ("single", ["A"])
#guard match evaluate (purchasePolicy .withGroup) sharedHierarchy h82998 with
  | .ok tr =>
    (tr.taggedVotes.any fun v => v.name == "low_price" && v.tier == .observed) &&
    (tr.taggedVotes.any fun v => v.name == "values_item" && v.tier == .roleDomainPrior)
  | .error _ => false

/-! ## Invariance Controls: Menu Reversal & Key Renaming -/
def pfg15830Reversed : ObservedContext := { pfg15830 with options := pfg15830.options.reverse }
def pfg15830Renamed : ObservedContext := {
  pfg15830 with
  options := pfg15830.options.map fun o =>
    { o with key := if o.key == "G" then "OPT1" else "OPT2" }
}

#guard evalOutcome policyPriorGate pfg15830Reversed == ("required", ["K"])
#guard evalOutcome policyPriorGate pfg15830Renamed == ("required", ["OPT2"])
#guard evalOutcome policyColdStart { pfg15830ColdStart with options := pfg15830ColdStart.options.reverse } == ("single", ["G"])

end LayeredContextCheck
