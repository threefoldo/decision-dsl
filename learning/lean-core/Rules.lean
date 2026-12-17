import DecisionPrinciples.V1

/- Review proofs about the existing definitions. These add no choice rule. -/
namespace CoreReview
open DecisionDSL DecisionDSL.Reconstruction DecisionDSL.Reconstruction.Explanation

variable {α : Type}

/-- A successful prediction cannot by itself establish the proposed premise. -/
theorem noGeneralConverse : ¬ (∀ P Q : Prop, (P → Q) → Q → P) :=
  fun converse => converse False True (fun _ => trivial) trivial

private theorem distinct [DecidableEq α] (xs : List α) : xs.eraseDups.Nodup := by
  cases xs with
  | nil => simp
  | cons x xs =>
    rw [List.eraseDups_cons, List.nodup_cons]
    exact ⟨by simp, distinct _⟩
termination_by xs.length
decreasing_by exact Nat.lt_succ_of_le (List.length_filter_le ..)

private theorem singleton {xs : List α} {a : α} (nd : xs.Nodup)
    (ha : a ∈ xs) (only : ∀ x ∈ xs, x = a) : xs = [a] := by
  cases xs with
  | nil => contradiction
  | cons x rest =>
    have hx := only x (by simp)
    subst x
    cases rest with
    | nil => rfl
    | cons y ys =>
      have hy := only y (by simp)
      subst y
      simp at nd

/-- Exact contract, including repeated offers of the same action. -/
theorem requirement_iff [DecidableEq α] (menu : List α) (test : α → Option Bool) (a : α) :
    chooseByRequirement menu test = some a ↔
      a ∈ menu ∧ test a = some true ∧ ∀ b ∈ menu, b ≠ a → test b = some false := by
  constructor
  · intro ok
    refine ⟨?_, chosen_satisfies ok, fun _ offered diff => rivals_violate ok offered diff⟩
    unfold chooseByRequirement at ok
    split at ok
    · rename_i x hx
      split at ok
      · cases ok
        apply List.mem_eraseDups.mp
        apply (List.filter_sublist (p := fun b => test b != some false)).subset
        rw [hx]
        simp
      · contradiction
    · contradiction
  · rintro ⟨ha, passes, rivals⟩
    have eq : menu.eraseDups.filter (fun b => test b != some false) = [a] := by
      apply singleton ((distinct menu).sublist List.filter_sublist) (by simp [ha, passes])
      intro b hb
      simp only [List.mem_filter, List.mem_eraseDups, bne_iff_ne] at hb
      by_cases same : b = a
      · exact same
      · exact (hb.2 (rivals b hb.1 same)).elim
    simp [chooseByRequirement, eq, passes]

/-- Soft preferences may prune the menu but cannot empty it, reorder it or add an action. -/
theorem soft_preserves (menu : List α) (tests : List (α → Bool)) (h : menu ≠ []) :
    (prioritizeAspects menu tests).Sublist menu ∧ prioritizeAspects menu tests ≠ [] := by
  induction tests generalizing menu with
  | nil => exact ⟨List.Sublist.refl _, h⟩
  | cons test tests ih =>
    change (prioritizeAspects (Basic.eliminateByAspect test menu) tests).Sublist menu ∧
      prioritizeAspects (Basic.eliminateByAspect test menu) tests ≠ []
    simp only [Basic.eliminateByAspect]
    split
    · exact ih menu h
    · rename_i hits
      obtain ⟨sub, nonempty⟩ := ih _ (mt List.isEmpty_iff.mpr hits)
      exact ⟨sub.trans List.filter_sublist, nonempty⟩

/-- Two feasible actions with distinct keys. All four conditions are necessary and sufficient. -/
theorem left_alone (a b : OptionModel α) (g : End)
    (ha : a.feasible = true) (hb : b.feasible = true) (diff : a.action ≠ b.action) :
    predict [a,b] g = [a.action] ↔
      a.routes.isSome ∧ b.routes.isSome ∧ g ∈ opportunities a ∧ g ∉ opportunities b := by
  cases ra : a.routes <;> cases rb : b.routes <;>
    simp [predict, ha, hb, ra, rb, prioritizeAspects, Basic.eliminateByAspect]
  by_cases left : g ∈ opportunities a <;> by_cases right : g ∈ opportunities b <;>
    simp [left, right, Ne.symm diff]

/-- The whole list of goals and survivor lists is independent of the recorded answer. -/
theorem same_predictions [DecidableEq α] (menu : List (OptionModel α)) (e : Evidence) (x y : α) :
    (explain menu e x).map (fun i => (i.goal, i.predicted)) =
    (explain menu e y).map (fun i => (i.goal, i.predicted)) := by
  simp [explain, Function.comp_def]

/-- Credit for a given goal requires a stated end or a supporting cue in the coding.
    The test checks nonblank references. Source fidelity and timing require separate review. -/
theorem credited_iff (e : Evidence) (g : End) (fit : Fit) (contrast complete : Bool) :
    credit fit contrast complete (e.forEnd g) ≠ .unknown ↔
      complete ∧ contrast ∧ (fit = .singlesOut ∨ fit = .narrows) ∧
      ¬ e.source.trimAscii.isEmpty ∧ ¬ e.account.trimAscii.isEmpty ∧
      (g ∈ e.stated ∨ ∃ c ∈ e.cues, g ∈ suggests c) := by
  have hc : (e.cues.any fun c => (suggests c).contains g) = true ↔
      ∃ c ∈ e.cues, g ∈ suggests c := by simp
  have hs : e.stated.contains g = true ↔ g ∈ e.stated := by simp
  rw [← hs, ← hc]
  clear hc hs
  unfold Evidence.forEnd
  cases e.stated.contains g <;> cases (e.cues.any fun c => (suggests c).contains g) <;>
    simp [credit, credit.grounded] <;> grind

/-- A hard requirement and a single soft goal agree on every unique selection if
    they test the very same routes on at least two distinct feasible actions. -/
theorem same_unique [DecidableEq α] (keys : List α) (routes : α → Option (List Route))
    (g : End) (a : α) (unique : keys.Nodup) (choice : 2 ≤ keys.length) :
    predict (keys.map fun k => ⟨k, routes k, true⟩) g = [a] ↔
    chooseByRequirement keys (fun k => (routes k).map fun rs => (rs.flatMap serves).contains g)
      = some a := by
  -- Returning the whole menu cannot single out an action here.
  have many : keys ≠ [a] := by
    intro h
    simp [h] at choice
  have allKeys : keys.filter (fun _ => true) = keys := by simp
  rw [requirement_iff]
  simp only [predict, prioritizeAspects, List.foldl_cons, List.foldl_nil, Basic.eliminateByAspect,
    List.filter_map, Function.comp_def, allKeys, List.any_map, opportunities,
    List.isEmpty_iff, List.map_eq_nil_iff, List.map_map, List.map_id',
    apply_ite (List.map (fun o : OptionModel α => o.action))]
  let hit := fun k => (((routes k).getD []).flatMap serves).contains g
  let meets := fun k => (routes k).map fun rs => (rs.flatMap serves).contains g
  have known (k) (ok : routes k ≠ none) : meets k = some (hit k) := by
    cases h : routes k with
    | none => exact (ok h).elim
    | some _ => simp [meets, hit, h]
  constructor
  · -- A single goal winner excludes the two fallback branches.
    intro result
    split at result
    · exact (many result).elim
    · rename_i complete
      have checks (k) (hk : k ∈ keys) : meets k = some (hit k) := by
        apply known
        intro missing
        exact complete (List.any_eq_true.mpr ⟨k,hk,by simp [missing]⟩)
      split at result
      · exact (many result).elim
      · have wins : keys.filter hit = [a] := result
        have pass : a ∈ keys.filter hit := by simp [wins]
        obtain ⟨ha, yes⟩ := List.mem_filter.mp pass
        refine ⟨ha, (checks a ha).trans (congrArg some yes), ?_⟩
        intro b hb different
        apply (checks b hb).trans
        cases test : hit b
        · rfl
        · have rival : b ∈ keys.filter hit := List.mem_filter.mpr ⟨hb,test⟩
          exact (different (by simpa [wins] using rival)).elim
  · -- A requirement winner gives a known assessment for every offered key.
    rintro ⟨ha, yes, others⟩
    have complete (k) (hk : k ∈ keys) : routes k ≠ none := by
      intro missing
      by_cases h : k = a
      · subst k
        simp [missing] at yes
      · have no := others k hk h
        simp [missing] at no
    have wins : keys.filter hit = [a] := by
      apply singleton (unique.sublist List.filter_sublist)
      · exact List.mem_filter.mpr ⟨ha, Option.some.inj ((known a (complete a ha)).symm.trans yes)⟩
      · intro b hb
        obtain ⟨offered, passes⟩ := List.mem_filter.mp hb
        by_cases h : b = a
        · exact h
        · have fails := Option.some.inj ((known b (complete b offered)).symm.trans (others b offered h))
          cases passes.symm.trans fails
    have noMissing : (keys.any fun k => (routes k).isNone) = false := by
      simpa [List.any_eq_false] using complete
    simp only [noMissing, Bool.false_eq_true, ↓reduceIte]
    change (if keys.filter hit = [] then keys else keys.filter hit) = [a]
    simp [wins]

/-- If waiting preserves the only prerequisite, that rule alone cannot force acting now. -/
theorem defer_only [DecidableEq α] (now later : α) (s : σ) (met : σ → Option Bool)
    (different : now ≠ later) :
    choosePreserving [now, later] (fun a => if a = now then .act s else .defer) met =
      (if met s = some false then some later else none) := by
  rcases h : met s with _ | ⟨_ | _⟩ <;>
    simp [choosePreserving, chooseByRequirement, List.eraseDups_cons,
      Ne.symm different, preservesPrerequisite, h]

-- The size premise matters. A sole offered action can survive a goal it cannot serve.
#guard predict [.mk "B" (some []) true] .function == ["B"]
#guard chooseByRequirement ["B"] (fun _ => some false) == none

-- An unknown route list reopens the entire feasible menu, including a known miss.
#guard predict [.mk "A" (some [.restore]) true, .mk "B" (some []) true,
                .mk "C" none true] .function == ["A","B","C"]

end CoreReview
