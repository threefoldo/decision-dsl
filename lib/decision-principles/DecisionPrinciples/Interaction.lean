import DecisionPrinciples.Motives

/- Conditional comparisons for a fixed person or group and time window.
   A channel describes an opportunity, never a preference. -/
namespace DecisionDSL.Interaction
open Reconstruction Reconstruction.Explanation

inductive Channel where
  | inPerson | liveRemote | message | apart
  deriving DecidableEq, Repr, Lean.FromJson, Lean.ToJson

inductive Activity where
  | onSite | live | noTask
  deriving DecidableEq, Repr, Lean.FromJson, Lean.ToJson

/-- Availability concerns the whole action in the specified window.
Minutes count the actor's total travel. Extra effort excludes travel. -/
structure Plan (α : Type) where
  key : α
  channel : Option Channel
  available : Option Bool
  minutes : Option Nat
  effort : Option Bool
  distanceKm : Option Nat := none
  deriving Lean.FromJson, Lean.ToJson

structure Situation (α : Type) where
  activity : Option Activity
  limitMinutes : Option Nat
  plans : List (Plan α)
  limitKm : Option Nat := none
  deriving Lean.FromJson, Lean.ToJson

structure Features where
  contact : Bool
  presence : Bool
  joint : Bool
  light : Bool
  deriving DecidableEq, Repr, Lean.ToJson

/-- Live remote interaction supports synchronous tasks. Text contact
cannot establish simultaneous participation. Both can support contact. -/
def offers (c : Channel) (a : Activity) (minutes : Nat) (effort : Bool) : Features :=
  let together := c == .inPerson
  let joint := match a with
    | .onSite => together
    | .live => together || c == .liveRemote
    | .noTask => false
  ⟨c != .apart, together, joint, minutes == 0 && !effort⟩

theorem remoteCannotSharePlace (a : Activity) (n : Nat) (e : Bool) :
    (offers .liveRemote a n e).presence = false := rfl

theorem onSiteRequiresPresence (c : Channel) (n : Nat) (e : Bool) :
    (offers c .onSite n e).joint = (offers c .onSite n e).presence := rfl

def possibilities {α} (x : Option α) (domain : List α) : List α :=
  match x with
  | some known => [known]
  | none => domain

/-- A distance cap is independent of the time needed to travel. -/
def withinRange (distance limit : Option Nat) : List Bool :=
  match limit, distance with
  | none, _ => [true]
  | some n, some d => [decide (d ≤ n)]
  | some _, none => [false,true]

/-- Only zero, positive and over-budget travel can change a comparison.
An absent limit imposes no hard travel budget. -/
def profiles {α} (p : Plan α) (activity : Activity) (limit km : Option Nat) :
    List (Option Features) :=
  let times := possibilities p.minutes [0,1,limit.getD 0 + 1]
  let modes := possibilities p.channel [.inPerson,.liveRemote,.message,.apart]
  let effort := possibilities p.effort [false,true]
  ((possibilities p.available [false,true]).flatMap fun ok =>
    (withinRange p.distanceKm km).flatMap fun near =>
    times.flatMap fun t =>
      if ok && near && limit.all (t ≤ ·) then
        modes.flatMap fun c => effort.map fun e => some (offers c activity t e)
      else [none]).eraseDups

/-- One shared task per completion. Within a plan, contact, presence and
joint activity must all come from the same channel. -/
def completions {α} (a : Activity) (limit km : Option Nat) :
    List (Plan α) → List (List (α × Features))
  | [] => [[]]
  | p :: ps =>
    let rest := completions a limit km ps
    (profiles p a limit km).flatMap fun f =>
      match f with
      | none => rest
      | some x => rest.map fun xs => (p.key,x) :: xs

inductive Priority where
  | contact | presence | sharedActivity | distance | presenceFirst | effortFirst | ease
  deriving DecidableEq, Repr, Lean.ToJson

/-- These are rival hypotheses. Missing a preferred feature does not
make an option physically impossible. -/
def criteria : Priority → List (Features → Bool)
  | .contact => [Features.contact]
  | .presence => [Features.contact, Features.presence]
  | .sharedActivity => [Features.contact, Features.joint]
  | .distance => [Features.contact, fun f => !f.presence]
  | .presenceFirst => [Features.contact, Features.presence, Features.light]
  | .effortFirst => [Features.light, Features.contact, Features.presence]
  | .ease => [Features.contact, Features.light]

def choose {α} (p : Priority) (world : List (α × Features)) : List α :=
  (prioritizeAspects world ((criteria p).map fun test x => test x.2)).map Prod.fst

structure Result (α : Type) where
  priority : Priority
  possible : List α
  guaranteed : List α
  deriving Lean.ToJson, DecidableEq

structure Comparison (α : Type) where
  feasible : List α
  alwaysAvailable : List α
  mayBeEmpty : Bool
  alwaysChoice : Bool
  results : List (Result α)
  deriving Lean.ToJson, DecidableEq

/-- An action is possible if it survives in at least one completion.
Guaranteed means it survives in every completion, including ties.
Use small menus: enumeration is exponential in the number of plans. -/
def compareOptions {α} [DecidableEq α] (s : Situation α) : Comparison α :=
  let ids := s.plans.map (·.key)
  let worlds := (possibilities s.activity [.onSite,.live,.noTask]).flatMap fun a =>
    completions a s.limitMinutes s.limitKm s.plans
  let menus := worlds.map fun w => w.map Prod.fst
  let union := fun (sets : List (List α)) => ids.filter fun k => sets.any (·.contains k)
  let common := fun (sets : List (List α)) => ids.filter fun k => sets.all (·.contains k)
  let policies : List Priority := [.contact,.presence,.sharedActivity,.distance,.ease,.presenceFirst,.effortFirst]
  let results := policies.map fun p =>
    let kept := worlds.map (choose p)
    Result.mk p (union kept) (common kept)
  ⟨union menus, common menus, menus.any List.isEmpty, menus.all (fun m => m.length ≥ 2), results⟩

/-- A forced or potentially forced action supplies no robust preference
contrast. Even a robust contrast needs independent evidence of the priority. -/
def distinguishes {α} [DecidableEq α] (c : Comparison α) (p : Priority) : Bool :=
  c.alwaysChoice && c.results.any fun r => r.priority == p && r.possible.length == 1

theorem forcedCannotDistinguish {α} [DecidableEq α] (c : Comparison α) (p : Priority)
    (h : c.alwaysChoice = false) : distinguishes c p = false := by
  simp [distinguishes, h]

/-- A sensitivity test: supply availability only where the source is silent.
Explicit constraints, including distance and travel time, still apply. -/
def assumeAccess {α} (s : Situation α) : Situation α :=
  {s with plans := s.plans.map fun p => {p with available := some (p.available.getD true)}}

/-- With only relationship evidence the preference for a particular
channel is always hypothetical. Keep evidence for the goal separate. -/
def connectionBasis (e : Evidence) : Grade :=
  if e.source.trimAscii.isEmpty || e.account.trimAscii.isEmpty then .unknown
  else if e.stated.contains .connection then .stated
  else if (e.forEnd .connection).isEmpty then .unknown else .context

def state {α} (c : Comparison α) : String :=
  if c.feasible.isEmpty then "unavailable"
  else if c.mayBeEmpty then "possiblyEmpty"
  else if c.feasible.length == 1 then "forced"
  else if !c.alwaysChoice then "possiblyForced"
  else "comparable"

/-- Return a fact only if all feasible completions agree. -/
def certain (xs : List Features) (test : Features → Bool) : Option Bool :=
  if xs.isEmpty then none
  else if xs.all test then some true
  else if xs.any test then none else some false

def capabilities {α} (s : Situation α) (p : Plan α) : Lean.Json :=
  let xs := (possibilities s.activity [.onSite,.live,.noTask]).flatMap fun a =>
    (profiles p a s.limitMinutes s.limitKm).filterMap id
  Lean.Json.mkObj [("contact", Lean.toJson (certain xs Features.contact)),
    ("presence", Lean.toJson (certain xs Features.presence)),
    ("joint", Lean.toJson (certain xs Features.joint)),
    ("light", Lean.toJson (certain xs Features.light))]

/-- The old and new contact tests share a menu. Neither sees the recorded
choice. No priority in this experiment is an inferred fact about the actor. -/
def trace (s : Situation String) (menu : List (OptionModel String)) (e : Evidence)
    (clues : List Motives.Clue) : Lean.Json :=
  let result := compareOptions s
  let access := compareOptions (assumeAccess s)
  let bond := clues.any fun c => c.source == e.source && c.candidates.contains .sustainBond
  let links := (Motives.possibleMotives .contact .connection).filter fun m =>
    bond && m == .sustainBond && connectionBasis e != .unknown
  Lean.Json.mkObj [("before", Lean.toJson (predict menu .connection)),
    ("basis", Lean.toJson (connectionBasis e)), ("linkedMotives", Lean.toJson links),
    ("state", Lean.toJson (state result)), ("after", Lean.toJson result),
    ("ifAvailable", Lean.toJson access),
    ("features", Lean.toJson (s.plans.map fun p => (p.key,capabilities s p)))]

end DecisionDSL.Interaction
