import DecisionPrinciples.V1

/- Compare two existing library operations by giving them exactly the same goal.
   The menu contains only feasible actions. The proofs cover arbitrary keys,
   any goal, any number of distinct keys, and missing or known route lists. -/
namespace CoreReview
open DecisionDSL DecisionDSL.Reconstruction DecisionDSL.Reconstruction.Explanation
variable {α : Type} [DecidableEq α]

private theorem erase_keys {keys : List α} (nd : keys.Nodup) : keys.eraseDups = keys := by
  induction keys with
  | nil => rfl
  | cons k ks ih =>
    obtain ⟨miss, rest⟩ := List.nodup_cons.mp nd
    have unchanged : ks.filter (fun a => !(a == k)) = ks := by
      apply List.filter_eq_self.mpr
      intro a ha
      have different : a ≠ k := fun h => miss (h ▸ ha)
      simp [different]
    rw [List.eraseDups_cons, unchanged, ih rest]

-- One action survives its most favorable completion if it can pass, or if
-- there is a completion in which no action passes and the soft test is skipped.
private theorem contender (keys : List α) (test : α → Option Bool) (k : α) (hk : k ∈ keys) :
    let hits := keys.filter fun j => (test j).getD (j == k)
    ((if hits = [] then keys else hits).any fun j => j == k) = true ↔
      test k ≠ some false ∨ ¬∃ a ∈ keys, test a = some true := by
  intro hits
  have self : k ∈ hits ↔ test k ≠ some false := by
    rcases h : test k with _ | ⟨_ | _⟩ <;> simp [hits, hk, h]
  have miss : test k = some false → (hits = [] ↔ ¬∃ a ∈ keys, test a = some true) := by
    intro fail
    rw [List.filter_eq_nil_iff]
    simp only [not_exists, not_and]
    apply forall_congr'
    intro a
    apply forall_congr'
    intro ha
    by_cases eq : a = k
    · subst a
      simp [fail]
    · rcases h : test a with _ | ⟨_ | _⟩ <;> simp [eq]
  rw [List.any_eq_true]
  simp only [beq_iff_eq, exists_eq_right]
  by_cases fail : test k = some false
  · rw [← miss fail]
    split <;> simp_all
  · simp only [fail, ne_eq, not_false_eq_true, true_or, iff_true]
    split
    · exact hk
    · exact self.mpr fail

/-- Evaluate the same goal without turning an unknown route list into a failure. -/
def servesGoal (g : End) (o : OptionModel α) : Option Bool :=
  o.routes.map fun rs => (rs.flatMap serves).contains g

/-- A known success excludes all known failures. Otherwise every key is possible. -/
theorem single_goal_winners (keys : List α) (rs : α → Option (List Route)) (g : End)
    (nd : keys.Nodup) :
    let menu : List (OptionModel α) := keys.map fun k => ⟨k,rs k,true⟩
    let test := fun k => (rs k).map fun routes => (routes.flatMap serves).contains g
    Motives.possibleWinners menu [servesGoal g] =
      if keys.any (fun k => test k == some true) then compatibleOptions keys [test] else keys := by
  intro menu test
  have allKeys : keys.filter (fun _ => true) = keys := by simp
  simp only [menu, Motives.possibleWinners, List.filter_map, Function.comp_def, allKeys,
    List.map_map, List.map_id', erase_keys nd, bne_self_eq_false, Bool.false_eq_true, ↓reduceIte,
    List.map_cons, List.map_nil, prioritizeAspects, List.foldl_cons, List.foldl_nil,
    Basic.eliminateByAspect, List.isEmpty_iff, List.map_eq_nil_iff,
    ← apply_ite (List.map (fun k => OptionModel.mk k (rs k) true)), List.any_map, servesGoal]
  simp only [List.any_eq_true, beq_iff_eq]
  split
  · rename_i existsHit
    apply List.filter_congr
    intro k hk
    apply Bool.eq_iff_iff.mpr
    refine (contender keys test k hk).trans ?_
    simp [existsHit]
  · rename_i noneHit
    apply List.filter_eq_self.mpr
    intro k hk
    exact (contender keys test k hk).mpr (Or.inr noneHit)

/-- Compare the same goal as a soft preference and as a single partial criterion.
    The two functions can differ only with at least three feasible actions. -/
theorem differ_iff (keys : List α) (rs : α → Option (List Route)) (g : End)
    (nd : keys.Nodup) :
    let menu : List (OptionModel α) := keys.map fun k => ⟨k,rs k,true⟩
    let test := fun k => (rs k).map fun routes => (routes.flatMap serves).contains g
    predict menu g ≠ Motives.possibleWinners menu [servesGoal g] ↔
      (∃ k ∈ keys, rs k = none) ∧ (∃ k ∈ keys, test k = some true) ∧
      (∃ k ∈ keys, test k = some false) := by
  intro menu test
  have winnersEq : Motives.possibleWinners menu [servesGoal g] =
      if keys.any (fun k => test k == some true) then compatibleOptions keys [test] else keys :=
    single_goal_winners keys rs g nd
  simp only [List.any_eq_true, beq_iff_eq] at winnersEq
  rw [winnersEq]
  let hit := fun k => (((rs k).getD []).flatMap serves).contains g
  have allKeys : keys.filter (fun _ => true) = keys := by simp
  have effect : predict menu g =
      if (keys.any fun k => (rs k).isNone) then keys
      else if keys.filter hit = [] then keys else keys.filter hit := by
    simp only [predict, menu, prioritizeAspects, List.foldl_cons, List.foldl_nil,
      Basic.eliminateByAspect, List.filter_map, Function.comp_def, allKeys,
      List.any_map, opportunities, List.isEmpty_iff, List.map_eq_nil_iff,
      List.map_map, List.map_id', apply_ite (List.map (fun o : OptionModel α => o.action))]
    rfl
  simp only [List.any_eq_true, Option.isNone_iff_eq_none] at effect
  rw [effect]
  by_cases missing : ∃ k ∈ keys, rs k = none
  · -- One unknown makes predict return the entire menu.
    rw [ite_eq_left missing]
    split
    · rename_i yes
      have dropped : compatibleOptions keys [test] = keys ↔ ¬∃ k ∈ keys, test k = some false := by
        unfold compatibleOptions
        rw [List.filter_eq_self]
        simp
      simp only [ne_eq, eq_comm (a := keys), dropped, Classical.not_not, missing, yes, true_and]
    · rename_i no
      simp [no]
  · -- With all lists supplied, the two procedures apply the same soft test.
    have known (k) (hk : k ∈ keys) : test k = some (hit k) := by
      cases h : rs k with
      | none => exact (missing ⟨k,hk,h⟩).elim
      | some l => simp [test, hit, h]
    have same : keys.filter hit = compatibleOptions keys [test] := by
      apply List.filter_congr
      intro k hk
      simp [known k hk]
      cases hit k <;> rfl
    have found : keys.filter hit = [] ↔ ¬∃ k ∈ keys, test k = some true := by
      rw [List.filter_eq_nil_iff]
      simp only [not_exists, not_and]
      apply forall_congr'
      intro k
      apply forall_congr'
      intro hk
      rw [known k hk]
      simp
    rw [ite_eq_right missing, ← same]
    by_cases yes : ∃ k ∈ keys, test k = some true
    · have nonempty : keys.filter hit ≠ [] := fun empty => found.mp empty yes
      simp [missing, nonempty, yes]
    · simp [missing, found.mpr yes, yes]

omit [DecidableEq α] in
/-- Once every route list is specified, a known hit excludes every known miss,
    whatever other routes and actions have been supplied. -/
theorem hit_excludes_miss (keys : List α) (routes : α → List Route) (g : End) (a b : α)
    (offered : a ∈ keys) (hit : g ∈ (routes a).flatMap serves)
    (miss : g ∉ (routes b).flatMap serves) :
    b ∉ predict (keys.map fun k => ⟨k, some (routes k), true⟩) g := by
  let test := fun k => ((routes k).flatMap serves).contains g
  have keep : a ∈ keys.filter test := List.mem_filter.mpr ⟨offered, List.contains_iff_mem.mpr hit⟩
  have notEmpty : keys.filter test ≠ [] := List.ne_nil_of_mem keep
  have allKeys : keys.filter (fun _ => true) = keys := by simp
  simp only [predict, prioritizeAspects, List.foldl_cons, List.foldl_nil, Basic.eliminateByAspect,
    List.filter_map, Function.comp_def, allKeys, List.any_map, opportunities,
    List.isEmpty_iff, List.map_eq_nil_iff, List.map_map, List.map_id',
    apply_ite (List.map (fun o : OptionModel α => o.action))]
  have complete : (keys.any fun k => (some (routes k)).isNone) = false := by simp
  simp only [complete, Bool.false_eq_true, ↓reduceIte]
  change b ∉ (if keys.filter test = [] then keys else keys.filter test)
  rw [ite_eq_right notEmpty]
  exact fun hb => miss (List.contains_iff_mem.mp (List.mem_filter.mp hb).2)

/-- With two distinct actions and the same single test the two procedures always agree. -/
theorem pair_agrees (a b : α) (diff : a ≠ b) (rs : α → Option (List Route)) (g : End) :
    let menu : List (OptionModel α) := [⟨a,rs a,true⟩, ⟨b,rs b,true⟩]
    predict menu g = Motives.possibleWinners menu [servesGoal g] := by
  intro menu
  apply Classical.byContradiction
  intro contrary
  have triple := (differ_iff [a,b] rs g (by simp [diff])).mp contrary
  cases ha : rs a <;> cases hb : rs b <;> simp [ha,hb] at triple <;> grind

-- Here A always serves the goal and B never does, whatever C could do.
private def exampleMenu : List (OptionModel String) :=
  [.mk "A" (some [.restore]) true, .mk "B" (some []) true, .mk "C" none true]

#guard predict exampleMenu .function == ["A","B","C"]
#guard Motives.possibleWinners exampleMenu [servesGoal .function] == ["A","C"]
end CoreReview
