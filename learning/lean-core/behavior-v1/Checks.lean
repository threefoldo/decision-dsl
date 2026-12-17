import DecisionPrinciples.V1

/- Read-only checks on the experimental V1 operations. The short menus here are
   authored controls. They contain no recorded answers, case identifiers or source text. -/
namespace BehaviorReview
open DecisionDSL Reconstruction Reconstruction.Explanation

/- 1. Is a condition binding? -/
section
open Standards

private def roles : List Plan := [⟨"act", some true⟩, ⟨"wait", some false⟩]
private def reports (required unmet passed : Bool) : List Signal :=
  (if required then [.checkRequired] else []) ++
  (if unmet then [.unverified] else []) ++
  (if passed then [.verified] else [])

private def standards (signals : List Signal) :=
  tests roles ⟨signals, none, none⟩

/-- All eight combinations. A favorable check never directs action by itself. -/
theorem wait_cases (required unmet passed : Bool) :
    directions (standards (reports required unmet passed)) =
      if required && unmet && !passed then ["wait"] else [] := by
  cases required <;> cases unmet <;> cases passed <;> decide

-- A necessary resource condition and a conditional practice have different force.
#guard directions (standards [.spareRequired, .affordable]) == []
#guard directions (standards [.conditionalPractice, .affordable]) == ["act"]

-- One unmet prerequisite competes with a regular practice.
private def competing :=
  Priority.collect [] (standards [.routine, .checkRequired, .unverified])
private def combine (edges : List Priority.Edge) :=
  Priority.resolve (roles.map (·.key)) competing edges

#guard (combine []).state == "conflict"
#guard (combine [("trustRequirement", "priorCommitment")]).kept == ["wait"]
#guard (combine [("priorCommitment", "trustRequirement")]).kept == ["act"]

/-- After an actual exclusion no sequence of soft preferences can restore an action. -/
theorem exclusion_persists {α : Type} (menu : List α) (criteria : List (α → Option Bool))
    (preferences : List (α → Bool)) (a : α) (c : α → Option Bool)
    (used : c ∈ criteria) (fails : c a = some false) :
    a ∉ prioritizeAspects (compatibleOptions menu criteria) preferences := by
  have excludes (xs : List α) (ts : List (α → Bool)) (absent : a ∉ xs) :
      a ∉ prioritizeAspects xs ts := by
    induction ts generalizing xs with
    | nil => exact absent
    | cons t ts ih =>
      apply ih
      simp only [Basic.eliminateByAspect]
      split
      · exact absent
      · exact fun h => absent (List.mem_filter.mp h).1
  apply excludes
  exact fun h => (mem_compatibleOptions _ _ _).mp h |>.2 c used fails

-- Actual exclusion first has a different implication.
#guard prioritizeAspects
    (compatibleOptions ["act", "wait"] [fun k => some (k == "wait")])
    [fun k => k == "act"] == ["wait"]

end

/- 2. Does the goal distinguish the options? -/
section
open Effectiveness

private def task (g : End) : Problem :=
  ⟨[⟨"left", none⟩, ⟨"right", none⟩], ⟨[], none, none⟩, [g], []⟩

def robust (g : End) (usePlans : Bool) (l r : Basis) :=
  (audit (task g) [(⟨"left", g⟩, l), (⟨"right", g⟩, r)] usePlans).robust

-- Check which observations are allowed to settle an effect independently of audit.
private def evidenceTypes : List Basis :=
  [.expectsYes, .expectsNo, .planYes, .planNo, .otherYes, .otherNo, .laterYes, .laterNo, .unknown]
#guard evidenceTypes.map (fixed false) ==
  [some true, some false, none, none, none, none, none, none, none]
#guard evidenceTypes.map (fixed true) ==
  [some true, some false, some true, some false, none, none, none, none, none]

def expected (usePlans : Bool) (l r : Basis) : List String :=
  match fixed usePlans l, fixed usePlans r with
  | some true, some false => ["left"]
  | some false, some true => ["right"]
  | _, _ => []

-- With one goal and no competing reasons, check both interpretations
-- of plan details and all nine kinds of evidence on each side (162 combinations per goal).
set_option maxHeartbeats 20000000 in
theorem one_goal (g : End) (b : Bool) (l r : Basis) : robust g b l r = expected b l r := by
  cases g <;> cases b <;> cases l <;> cases r <;> decide

/-- Neither the fact that a reason was stated nor the name of a winning action
    supplies an ordering. The speaker and both endpoints must qualify. -/
theorem order_needs_both (rs : List Priority.Reason) (c : Priority.Claim)
    (h : Priority.admissible rs c = true) :
    (c.kind = .actorComparison ∨ c.kind = .primaryInScope) ∧
      (∃ r ∈ rs, r.name = c.first) ∧ (∃ r ∈ rs, r.name = c.second) := by
  simpa [Priority.admissible, and_assoc] using h

end

/- 3. When does fit receive credit? -/
section
private def menu : List (OptionModel String) :=
  [⟨"left", some [.lowerExposure], true⟩, ⟨"right", some [.assistance], true⟩]
private def evidence : Explanation.Evidence :=
  ⟨"control", "two stated goals", [], [.security, .care]⟩

-- Change only the key supplied to the scorer. Both answers can look supported.
#guard leading (explain menu evidence "left") == [.security]
#guard leading (explain menu evidence "right") == [.care]
#guard leading (explain menu {evidence with account := ""} "left") == []
#guard leading (explain menu {evidence with stated := []} "right") == []
#guard leading (explain menu {evidence with stated := [], cues := [.recipientNeed]} "right") == [.care]

-- All nonblank references to the same codes produce exactly the same credit.
theorem same_credit (s t x y : String) (sok : s.trimAscii.isEmpty = false)
    (tok : t.trimAscii.isEmpty = false) (xok : x.trimAscii.isEmpty = false)
    (yok : y.trimAscii.isEmpty = false) (e : Explanation.Evidence)
    (g : End) (fit : Fit) (contrast complete : Bool) :
    credit fit contrast complete ({e with source := s, account := x}.forEnd g) =
    credit fit contrast complete ({e with source := t, account := y}.forEnd g) := by
  unfold Evidence.forEnd
  cases e.stated.contains g <;>
    cases (e.cues.any fun c => (suggests c).contains g) <;>
    simp [credit, credit.grounded, sok, tok, xok, yok]

end
end BehaviorReview

/- 4. Does a directional candidate require a complete account? -/
namespace BehaviorReview.Donation
open DecisionDSL Abduction

/-- The current dictionary can discharge every listed gap for the help template only.
    Even then, a blocker or lack of a route may prevent a directional result. -/
theorem no_gaps (facts : List Fact) (c : Candidate) (mem : c ∈ hypotheses facts) :
    c.gaps = [] ↔
      c.principle = "help" ∧ .helpAim ∈ facts ∧
      (.pooling ∈ facts ∨ .effective ∈ facts) ∧
      (.effective ∈ facts ∨ .confidence ∈ facts) := by
  simp only [hypotheses, List.mem_append, List.mem_filter, List.mem_cons,
             List.not_mem_nil, or_false] at mem
  rcases mem with (rfl | rfl) | ⟨(rfl | rfl | rfl | rfl | rfl | rfl),_⟩ <;> simp
  grind

/-- Every generated chain inherits its candidate and its gaps. -/
theorem generated (s : Situation) (c : Chain) (mem : c ∈ generate s) :
    c.toCandidate ∈ hypotheses s.facts := by
  unfold generate at mem
  simp only [List.mem_mergeSort, List.mem_filterMap] at mem
  obtain ⟨source,h,ok⟩ := mem
  split at ok
  · contradiction
  · cases ok
    exact h

/-- The direction list tests anchors and the surviving keys. Gap count can affect
    the order of the candidates but is absent from this membership condition. -/
theorem direction_iff (cs : List Chain) (key : String) :
    key ∈ directions cs ↔ ∃ c ∈ cs, c.anchors ≠ [] ∧ c.kept = [key] := by
  have singleton (xs : List String) : xs.length = 1 ∧ key ∈ xs ↔ xs = [key] := by
    cases xs with
    | nil => simp
    | cons h t => cases t <;> simp [eq_comm]
  simp [directions, and_assoc, singleton]

private def options : List Alternative := [⟨"act",[.assistance]⟩,⟨"wait",[.reserve]⟩]
#guard (generate ⟨options,[.helpAim,.effective]⟩).any (fun c => c.gaps.isEmpty && c.kept == ["act"])
#guard directions (generate ⟨options,[.helpAim,.effective,.failure]⟩) == []
#guard directions (generate ⟨options,[.need]⟩) == ["act"]
end BehaviorReview.Donation

/- 5. Which answers can get a leading goal? -/
namespace BehaviorReview.Credit
open DecisionDSL Reconstruction Reconstruction.Explanation

variable {α : Type}

private theorem leaders_exist (readings : List (Interpretation α)) :
    leading readings ≠ [] ↔ ∃ i ∈ readings, i.grade ≠ .unknown := by
  have someGrade (i : Interpretation α) :
      i.grade ≠ .unknown ↔ i.grade = .stated ∨ i.grade = .context := by cases i.grade <;> decide
  simp only [leading, List.map_eq_nil_iff, ne_eq, someGrade]
  split
  · rename_i empty
    have missing := List.filter_eq_nil_iff.mp (List.isEmpty_iff.mp empty)
    simp only [beq_iff_eq] at missing
    simp [List.filter_eq_nil_iff]
    grind
  · rename_i stated
    have nonempty := mt List.isEmpty_iff.mpr stated
    obtain ⟨x, hx⟩ := List.exists_mem_of_ne_nil _ nonempty
    obtain ⟨mem,grade⟩ := List.mem_filter.mp hx
    exact iff_of_true nonempty ⟨x,mem, Or.inl (beq_iff_eq.mp grade)⟩

private theorem evidence_ok (e : Evidence) (g : End) (src : e.source.trimAscii.isEmpty = false) :
    credit .singlesOut true true (e.forEnd g) ≠ .unknown ↔
      e.account.trimAscii.isEmpty = false ∧ (e.forEnd g).isEmpty = false := by
  unfold Evidence.forEnd
  cases e.stated.contains g <;> cases (e.cues.any fun c => (suggests c).contains g) <;>
    simp [credit, credit.grounded, src] <;> grind

private theorem prediction_forms (a b : OptionModel α) (g : End)
    (ha : a.feasible = true) (hb : b.feasible = true) :
    predict [a,b] g = [a.action,b.action] ∨
    (a.routes.isSome ∧ b.routes.isSome ∧
      (predict [a,b] g = [a.action] ∨ predict [a,b] g = [b.action])) := by
  simp only [predict, prioritizeAspects, Basic.eliminateByAspect, List.foldl_cons, List.foldl_nil]
  cases ra : a.routes <;> cases rb : b.routes <;> simp [ha,hb,ra,rb]
  by_cases l : g ∈ opportunities a <;> by_cases r : g ∈ opportunities b <;> simp [l,r]

/-- For a valid pair and source, nonempty leaders are equivalent to a coded goal
    with a nonblank passage pointer that selects this key alone. In particular the
    opposite key can pass the same test for another goal. No priority is tested. -/
theorem leaders_iff [DecidableEq α] (a b : OptionModel α) (e : Evidence) (x : α)
    (ha : a.feasible = true) (hb : b.feasible = true) (distinct : a.action ≠ b.action)
    (src : e.source.trimAscii.isEmpty = false) (valid : x = a.action ∨ x = b.action) :
    leading (explain [a,b] e x) ≠ [] ↔
    ∃ g ∈ hypotheses [a,b] e, e.account.trimAscii.isEmpty = false ∧
      (e.forEnd g).isEmpty = false ∧ predict [a,b] g = [x] := by
  rw [leaders_exist]
  have project (ends : List End) (f : End → Interpretation α) :
      (∃ i ∈ ends.map f, i.grade ≠ .unknown) ↔ ∃ g ∈ ends, (f g).grade ≠ .unknown := by
    constructor
    · rintro ⟨i, mem, ok⟩
      obtain ⟨g,hg,rfl⟩ := List.mem_map.mp mem
      exact ⟨g,hg,ok⟩
    · rintro ⟨g,hg,ok⟩
      exact ⟨f g, List.mem_map.mpr ⟨g,hg,rfl⟩, ok⟩
  unfold explain
  rw [project]
  apply exists_congr
  intro g
  apply and_congr_right
  intro _
  rcases prediction_forms a b g ha hb with p | ⟨ka,kb,(p|p)⟩ <;>
    rcases valid with rfl | rfl <;>
    simp [assess, List.eraseDups_cons, Ne.symm distinct, *]
  all_goals first | exact noCreditWithoutContrast .. | rfl | simpa using (evidence_ok e g src)
end BehaviorReview.Credit

/- The same input can enter two comparisons. Check what each use actually entails. -/
namespace BehaviorReview.Donation
open DecisionDSL Abduction
private def needOnly : Standards.Evidence := Standards.supplement [.need] ⟨[], none, none⟩

#guard needOnly.signals == [.valuedBenefit]
#guard Standards.directions
  (Standards.tests [⟨"act",some true⟩, ⟨"wait",some false⟩] needOnly) == []
#guard (generate ⟨options,[.need]⟩).any fun c =>
  c.principle == "help" && c.anchors == [.need] && c.gaps.length == 3 && c.kept == ["act"]
#guard directions (generate ⟨options,[]⟩) == []
end BehaviorReview.Donation
