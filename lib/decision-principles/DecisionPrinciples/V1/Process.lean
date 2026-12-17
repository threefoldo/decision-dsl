import DecisionPrinciples.V1.Properties

/-! Reusable operations for executing a binary comparison. The caller binds
    the names and supplies the evidence. There is no recorded answer here. -/
namespace DecisionDSL.Process
open Priority

/-- A necessary condition can give a reason to clear an obstacle. Its
    satisfaction alone says nothing about whether the goal will be achieved. -/
def progress (active required : Bool) (met : Option Bool)
    (keys : List String) (effects : List (String × Option Bool)) : Option String :=
  if active && required && met == some false then Properties.select keys effects else none

theorem progress_needs_contrast {active required : Bool} {met : Option Bool}
    {keys : List String} {effects : List (String × Option Bool)} {winner : String}
    (h : progress active required met keys effects = some winner) :
    active = true ∧ required = true ∧ met = some false ∧
    (effects.lookup winner).join = some true ∧
    ∀ rival ∈ keys, rival ≠ winner → (effects.lookup rival).join = some false := by
  unfold progress at h
  split at h
  · rename_i gate
    simp only [Bool.and_eq_true, beq_iff_eq] at gate
    exact ⟨gate.1.1, gate.1.2, gate.2, Properties.selectedPasses h,
      fun _ offered diff => rivals_violate (satisfies := fun k => (effects.lookup k).join)
        h offered diff⟩
  · contradiction

/-- One intermediate vertex for each new edge, in derivation order.
    Never count alternate routes as extra votes. -/
structure Via where
  left : String
  mid : String
  right : String
  deriving DecidableEq, Repr

def infer (edges : List Edge) (through : String → Bool) : List Via := Id.run do
  let names := (edges.flatMap fun (a,b) => [a,b]).eraseDups
  let mut known := edges
  let mut added := []
  for mid in names do
    if through mid then
      let left := known.filter (·.2 == mid)
      let right := known.filter (·.1 == mid)
      for x in left do
        for y in right do
          unless known.contains (x.1,y.2) do
            known := (x.1,y.2) :: known
            added := Via.mk x.1 mid y.2 :: added
  return added.reverse

/-- A fixed strict order still compares its endpoints when an intermediate
    reason happens to be absent in the current situation. -/
def closure (edges : List Edge) : List Edge :=
  edges ++ (infer edges (fun _ => true)).map fun v => (v.left,v.right)

/-- Access, unresolved contradictions and positive comparisons stay separate.
    The caller may explicitly assume the offered menu is available. -/
structure Comparison where
  access : List (String × Option Bool)
  assumeOffered : Bool
  shared : List String
  mixed : List String
  unpaired : List String
  votes : List Reason
  deriving Lean.ToJson, DecidableEq, Repr

def Comparison.screen (c : Comparison) : Option Result :=
  let possible := Properties.admissible c.access
  if possible.isEmpty then some ⟨"unavailable", [], []⟩
  else if !c.assumeOffered && c.access.any (·.2.isNone) then some ⟨"incomplete", [], possible⟩
  else if possible.length == 1 then some ⟨"required", [], possible⟩
  else if !c.mixed.isEmpty then some ⟨"mixedEffects", [], possible⟩
  else if !c.unpaired.isEmpty then some ⟨"unanswered", [], possible⟩
  else if c.votes.isEmpty && !c.shared.isEmpty then some ⟨"tie", [], possible⟩
  else none

def execute (c : Comparison) (order : List Edge) : Result :=
  match c.screen with
  | some result => result
  | none => Priority.resolve (Properties.admissible c.access) c.votes (closure order)

def selects (r : Result) (key : String) : Bool :=
  (r.state == "single" || r.state == "required") && r.kept == [key]

/-- An option with unknown access can appear alone in the remaining menu.
    In strict mode this does not select it. -/
theorem strict_gap_stays_open (c : Comparison) (order : List Edge)
    (strict : c.assumeOffered = false) (gap : c.access.any (·.2.isNone) = true)
    (key : String) : selects (execute c order) key = false := by
  cases avail : (Properties.admissible c.access).isEmpty <;>
    simp [execute, Comparison.screen, strict, gap, avail] <;> rfl

theorem excludes_blocked (c : Comparison) (order : List Edge) (key : String)
    (h : key ∈ (execute c order).kept) :
    ∃ v, (key, v) ∈ c.access ∧ v ≠ some false := by
  apply Properties.noViolation
  cases sc : c.screen with
  | some result =>
    simp only [execute, sc] at h
    simp only [Comparison.screen] at sc
    repeat' split at sc
    all_goals cases sc <;> first | exact h | contradiction
  | none =>
    simp only [execute, sc, Priority.resolve] at h
    repeat' split at h
    all_goals first | exact h | contradiction | exact (List.mem_filter.mp h).1

/-- Each witness chooses an existing positive reason. No comparison can
    generate a motive when the direction is unsupported. -/
def localOrders (c : Comparison) (target : String) : List (List Edge) :=
  match c.screen with
  | some r => if selects r target then [[]] else []
  | none => Priority.witnesses (Properties.admissible c.access) c.votes [] target

end DecisionDSL.Process
