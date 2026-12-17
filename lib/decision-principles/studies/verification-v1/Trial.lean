import DecisionPrinciples.V1

/- A retrospective sensitivity test on CaseTrace predictions.
   No observed key, source name, domain or plan label enters the policy. -/
open Lean DecisionDSL.Reconstruction DecisionDSL.Reconstruction.Explanation

namespace Verification

/-- The same deterministic prediction cannot uniquely recover two different answers. -/
theorem sameProgram {Input Action : Type} (predict : Input → List Action)
    {x y : Input} (same : x = y) {a b : Action} (different : a ≠ b)
    (left : predict x = [a]) : predict y ≠ [b] := by
  subst y
  rw [left]
  exact fun h => different (List.cons.inj h).1

/-- Only the eligibility of a care vote changes. Keep the original hypothesis in the trace. -/
def needAlone (cues : List Cue) (stated : List End) : Bool :=
  cues.contains .recipientNeed && !stated.contains .care &&
    !cues.any fun c => c != .recipientNeed && (suggests c).contains .care

#guard needAlone [.recipientNeed] []
#guard needAlone [.recipientNeed, .recipientNeed, .sourceDoubt] [.security]
#guard !(needAlone [.recipientNeed] [.care])
#guard !(needAlone [.recipientNeed, .recipientTaste] [])
#guard !(needAlone [] [])

structure Predictions where
  keys : List String
  cues : List Cue
  stated : List End
  goals : List (End × List String)
  motives : List (String × List String)
  deriving FromJson

def votes (p : Predictions) (withhold : Bool) : List (List String) :=
  let eligible := p.goals.filter fun g => !(withhold && g.1 == .care)
  (eligible.map Prod.snd ++ p.motives.map Prod.snd).filter (·.length == 1)

/-- Removing votes can withdraw a single direction or break a conflict.
    It cannot give a previously excluded action a new supporting vote. -/
theorem noNewVote (p : Predictions) (withhold : Bool) (v : List String)
    (h : v ∈ votes p withhold) : v ∈ votes p false := by
  obtain ⟨h, one⟩ := List.mem_filter.mp h
  refine List.mem_filter.mpr ⟨?_, one⟩
  rcases List.mem_append.mp h with g | m
  · obtain ⟨goal, member, rfl⟩ := List.mem_map.mp g
    have keep := (List.mem_filter.mp member).1
    exact List.mem_append.mpr (.inl (List.mem_map.mpr ⟨goal, List.mem_filter.mpr ⟨keep, rfl⟩, rfl⟩))
  · exact List.mem_append.mpr (.inr m)

structure Forecast where
  kept : List String
  state : String
  deriving ToJson, FromJson, DecidableEq

/-- Compare with CaseTrace.evidenceContrast on every run before trusting the variant. -/
def combine (p : Predictions) (withhold : Bool) : Forecast :=
  let directions := votes p withhold
  let kept := p.keys.filter fun k => directions.isEmpty || directions.any (·.contains k)
  ⟨kept, if directions.isEmpty then "open" else if kept.length == 1 then "single" else "conflict"⟩

/-- On a pair, removing care as a vote cannot turn an exclusion into a unique match. -/
theorem noRepair (p : Predictions) (withhold : Bool) (a : String)
    (pair : p.keys.length = 2) (excluded : a ∉ (combine p false).kept) :
    (combine p withhold).kept ≠ [a] := by
  intro unique
  have mem : a ∈ (combine p withhold).kept := by simp [unique]
  obtain ⟨offered, kept⟩ := List.mem_filter.mp mem
  apply excluded
  refine List.mem_filter.mpr ⟨offered, ?_⟩
  simp only [Bool.or_eq_true] at kept ⊢
  rcases kept with empty | backed
  · have both : (combine p withhold).kept = p.keys := by
      apply List.filter_eq_self.mpr
      intro k _
      simp [empty]
    rw [both] at unique
    simp [unique] at pair
  · obtain ⟨vote, h, contains⟩ := List.any_eq_true.mp backed
    exact .inr (List.any_eq_true.mpr ⟨vote, noNewVote p withhold vote h, contains⟩)

def trial (p : Predictions) : Json :=
  let withhold := needAlone p.cues p.stated && p.goals.any (·.1 == .care)
  Json.mkObj [("original", toJson (combine p false)), ("withheldCare", toJson withhold),
              ("candidate", toJson (combine p withhold))]

/-- Only the last step receives an answer. Score the already frozen sets. -/
structure Comparison where
  keys : List String
  observed : String
  original : List String
  candidate : List String
  deriving FromJson

def grade (keys : List String) (answer : String) (kept : List String) : Except String String := do
  match assess keys answer kept with
  | .singlesOut => return "single"
  | .conflicts => return "contrary"
  | .leavesOpen => return "open"
  | _ => throw "invalid binary comparison"

def score (r : Comparison) : Except String Json := do
  unless r.keys.length == 2 && r.keys.eraseDups == r.keys && r.keys.contains r.observed do
    throw "invalid menu or observation"
  let some other := r.keys.find? (· != r.observed) | throw "missing rival"
  return Json.mkObj [
    ("fit", toJson (← grade r.keys r.observed r.original)),
    ("candidateFit", toJson (← grade r.keys r.observed r.candidate)),
    ("flipped", toJson (← grade r.keys other r.original)),
    ("candidateFlipped", toJson (← grade r.keys other r.candidate))]

end Verification

private def fields (j : Json) (names : List String) : Except String Unit := do
  let obj ← j.getObj?
  unless obj.size == names.length && names.all obj.contains do
    throw s!"expected only {names}"

def main (args : List String) : IO Unit := do
  let run := fun (j : Json) => do
    match args with
    | ["--forward"] =>
      fields j ["keys", "cues", "stated", "goals", "motives"]
      let p : Verification.Predictions ← fromJson? j
      let results := p.goals.map Prod.snd ++ p.motives.map Prod.snd
      unless p.keys.length == 2 && p.keys.eraseDups == p.keys &&
          results.all (fun xs => !xs.isEmpty && xs.eraseDups == xs && xs.all p.keys.contains) do
        throw "invalid CaseTrace predictions"
      return Verification.trial p
    | ["--score"] =>
      fields j ["keys", "observed", "original", "candidate"]
      Verification.score (← fromJson? j)
    | _ => throw "expected --forward or --score"
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (Json.parse line).bind run with
    | .error err => throw (IO.userError err)
    | .ok j => IO.println j.compress
