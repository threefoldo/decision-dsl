import DecisionPrinciples.V1
import DecisionPrinciples.V1.LayeredContext

/- Read-only checks for the design review. These use the existing operations. -/
namespace DecisionDSL.Design
open Basic Interaction

/-- The existing numeric review requires six supplied assessments on a common scale. -/
theorem weakestLink_meets (d : DecisionQuality) (level : Rat) :
    level ≤ weakestLink d ↔
    level ≤ d.frame ∧ level ≤ d.alternatives ∧ level ≤ d.information ∧
    level ≤ d.values ∧ level ≤ d.reasoning ∧ level ≤ d.commitment := by
  simp only [weakestLink, Std.le_min_iff]

variable {α : Type}

/-- Soft aspects only eliminate options and cannot empty a nonempty menu. -/
theorem softChoices (menu : List α) (tests : List (α → Bool)) :
    (prioritizeAspects menu tests).Sublist menu ∧
    (menu ≠ [] → prioritizeAspects menu tests ≠ []) := by
  induction tests generalizing menu with
  | nil => exact ⟨List.Sublist.refl _, id⟩
  | cons test tests ih =>
    change (prioritizeAspects (eliminateByAspect test menu) tests).Sublist menu ∧
      (menu ≠ [] → prioritizeAspects (eliminateByAspect test menu) tests ≠ [])
    obtain ⟨sub, keep⟩ := ih (eliminateByAspect test menu)
    refine ⟨sub.trans ?_, fun h => keep ?_⟩
    · simp only [eliminateByAspect, List.isEmpty_iff]
      split
      · exact List.Sublist.refl _
      · exact List.filter_sublist
    · simp only [eliminateByAspect, List.isEmpty_iff]
      split
      · exact h
      · assumption

/-- Appending a preference differs from changing the order or the menu. -/
theorem append_narrows (menu : List α) (first more : List (α → Bool)) :
    (prioritizeAspects menu (first ++ more)).Sublist (prioritizeAspects menu first) := by
  unfold prioritizeAspects
  rw [List.foldl_append]
  exact (softChoices _ more).1

private theorem profile_onSite (plan : Plan α) (limit km : Option Nat) (x : Features)
    (h : some x ∈ profiles plan .onSite limit km) : x.joint = x.presence := by
  simp only [profiles, List.mem_eraseDups, List.mem_flatMap] at h
  obtain ⟨_, _, _, _, t, _, ht⟩ := h
  split at ht
  · simp only [List.mem_flatMap, List.mem_map, Option.some.injEq] at ht
    obtain ⟨c, _, e, _, rfl⟩ := ht
    exact onSiteRequiresPresence c t e
  · simp at ht

private theorem world_onSite (plans : List (Plan α)) (limit km : Option Nat)
    (world : List (α × Features)) (hw : world ∈ completions .onSite limit km plans)
    (item : α × Features) (hi : item ∈ world) : item.2.joint = item.2.presence := by
  induction plans generalizing world with
  | nil => simp [completions] at hw; subst world; simp at hi
  | cons p ps ih =>
    rw [completions, List.mem_flatMap] at hw
    obtain ⟨_ | x, hx, tail⟩ := hw
    · exact ih world tail hi
    · obtain ⟨rest, hr, rfl⟩ := List.mem_map.mp tail
      rcases List.mem_cons.mp hi with rfl | hin
      · exact profile_onSite p limit km x hx
      · exact ih rest hr hin

/-- For an on-site task the two motives have identical predictions in *every*
    completion. They still have different meanings and require separate evidence. -/
theorem onSite_same_choices (plans : List (Plan α)) (limit km : Option Nat) :
    (completions .onSite limit km plans).map (choose .sharedActivity) =
    (completions .onSite limit km plans).map (choose .presence) := by
  apply List.map_congr_left
  intro world hw
  let contact := fun x : α × Features => x.2.contact
  let kept := eliminateByAspect contact world
  have sub : kept.Sublist world := (softChoices world [contact]).1
  have same : kept.filter (fun x => x.2.joint) = kept.filter (fun x => x.2.presence) :=
    List.filter_congr fun x hx => world_onSite plans limit km world hw x (sub.subset hx)
  change (eliminateByAspect (fun x => x.2.joint) kept).map Prod.fst =
         (eliminateByAspect (fun x => x.2.presence) kept).map Prod.fst
  simp only [eliminateByAspect, same]

/-- A synchronous task allows a remote participant. The on-site shortcut fails here. -/
example : let w := [(0, offers .inPerson .live 1 false), (1, offers .liveRemote .live 0 false)]
    choose .sharedActivity w = [0, 1] ∧ choose .presence w = [0] := by decide

open LayeredContext

/-- The notebook's shortcut at the property boundary. Early return is sound
    even if the direct claims disagree, and must preserve their provenance. -/
def directFirst (mode : ResolutionMode) (ctx : ObservedContext) (kh : KnowledgeHierarchy)
    (subject prop : String) (speaker : Option SpeakerRole) : ResolvedValue :=
  let active := activeClaims ctx
  match observedCandidates active subject prop speaker with
  | [] => resolveCandidates (priorCandidates mode ctx kh active subject prop)
  | head :: tail => resolveCandidates (head :: tail)

theorem directFirst_eq : directFirst = @resolveProperty := by
  funext mode ctx kh subject prop speaker
  unfold directFirst
  cases h : observedCandidates (activeClaims ctx) subject prop speaker with
  | nil => simp only [resolveProperty, h, List.nil_append]
  | cons c rest =>
    rw [observed_dominates_priors mode ctx kh subject prop speaker c rest h]
    simp only [resolveProperty, h, strict_priorCandidates_empty, List.append_nil]

/-- Strict mode omits defaults. It still accepts an earlier, actor-attributed
    input of assumed basis if the caller supplies it. This is a synthetic test. -/
example :
    let ctx : ObservedContext := {
      domain := "test"
      options := [{ key := "a" }, { key := "b" }]
      claims := [{
        subject := "actor", prop := "available", value := .b true
        basis := .assumed, sourceRef := "assumption" }] }
    let p : Premise := {
      subject := "actor", prop := "available", expected := .b true, allowPrior := false }
    (checkPremise .strict ctx { rules := [] } p).satisfied = true := by decide

/-- In the pilot, changing option provenance alone cannot affect *any* returned
    trace or error. A reviewer still needs this information to interpret the result. -/
theorem option_basis_invariant (pol : Policy) (kh : KnowledgeHierarchy)
    (ctx : ObservedContext) (relabel : OptionItem → Basis) :
    evaluate pol kh { ctx with options := ctx.options.map fun (o : OptionItem) => { o with basis := relabel o } } =
    evaluate pol kh ctx := by
  let other := { ctx with options := ctx.options.map fun (o : OptionItem) => { o with basis := relabel o } }
  have hp : ∀ ps, checkPremises pol.mode other kh ps = checkPremises pol.mode ctx kh ps :=
    fun _ => rfl
  have hk : other.options.map (·.key) = ctx.options.map (·.key) := by
    simp [other, List.map_map, Function.comp_def]
  have ha : other.options.map OptionItem.toAlternative = ctx.options.map OptionItem.toAlternative := by
    simp [other, List.map_map, Function.comp_def, OptionItem.toAlternative]
  change evaluate pol kh other = evaluate pol kh ctx
  unfold evaluate validateContext runStage1 runStage2
  simp only [hk, ha, hp]
  rfl

#print axioms weakestLink_meets
#print axioms softChoices
#print axioms append_narrows
#print axioms onSite_same_choices
#print axioms directFirst_eq
#print axioms option_basis_invariant

end DecisionDSL.Design
