-- Generated from nbs/1216-family-visit.rnb.json by design/context-and-process/lean --book 1216-family-visit --export

-- Cell 6 · LIB
import DecisionPrinciples.V1
open DecisionDSL DecisionDSL.Basic DecisionDSL.Interaction

#check (compareOptions (α := String))  -- Lesson · inspect the type

-- Cell 9 · VISIT
-- Case · generated from the study's interaction input
def visit : Situation String := {
  activity := some .onSite, limitMinutes := none, limitKm := none
  plans := [
    { key := "A", channel := some .inPerson,
      available := some true, minutes := some 720,
      effort := none, distanceKm := none },
    { key := "B", channel := some .apart,
      available := some true, minutes := some 0,
      effort := some false, distanceKm := none },
    { key := "C", channel := some .liveRemote,
      available := none, minutes := some 0,
      effort := some false, distanceKm := none }
  ]
}
#eval visit.plans.map fun p => (p.key, p.available, p.minutes)  -- Lesson

-- Cell 11 · FORECAST
-- Lesson · name the output of one library call
def forecast := compareOptions visit

#eval forecast.feasible
#eval forecast.alwaysAvailable

-- Cell 15 · WORLDS
-- Lesson · expose the menus inside compareOptions
def worldsFor (s : Situation String) :=
  (possibilities s.activity [.onSite, .live, .noTask]).flatMap
    fun task => completions task s.limitMinutes s.limitKm s.plans

def worlds := worldsFor visit
def keys (xs : List (String × Features)) := xs.map Prod.fst

#eval worlds.map keys

-- Cell 18
-- Lesson · print the features of each available plan
#eval worlds.forM fun w => do
  IO.println s!"menu {keys w}"
  for (key, f) in w do
    IO.println (s!"  {key}  contact {f.contact}  presence {f.presence}  " ++
      s!"joint {f.joint}  light {f.light}")

-- Cell 24 · STEPS
-- Lesson · read two features from a pair
def contact (p : String × Features) := p.2.contact
def here    (p : String × Features) := p.2.presence

-- Compare the individual steps with the library's named routine
#eval worlds.forM fun w => do
  let first := keys (eliminateByAspect contact w)
  let both := keys (prioritizeAspects w [contact, here])
  IO.println s!"menu {keys w} → contact {first} → presence {both}"
  IO.println s!"  choose .presence returns {choose .presence w}"

-- Cell 30 · REPORT
-- Lesson · shorten names for display
def label {α} [Repr α] (x : α) := (reprStr x).splitOn "." |>.getLast!

#eval forecast.results.forM fun r => do
  let name := label r.priority
  IO.println s!"{name}   possible {r.possible}   guaranteed {r.guaranteed}"

-- Cell 34
-- Record · the writer visited
def recorded := "A"

-- Lesson · give the library the original keys, one record and one prediction
def grade (answer : String) (r : Interaction.Result String) :=
  Reconstruction.assess (visit.plans.map (·.key)) answer r.possible

-- Test · change only the record to B
#eval forecast.results.forM fun r => do
  let actual := label (grade recorded r)
  let control := label (grade "B" r)
  IO.println s!"{label r.priority}   {recorded} {actual}   B {control}"

-- Cell 37 · COMPARE
-- Lesson · print two rows of an ordinary library forecast
def compareTask (s : Situation String) : IO Unit := do
  IO.println (s.activity.map label |>.getD "unknown")
  for r in (compareOptions s).results do
    if r.priority == .presence || r.priority == .sharedActivity then
      IO.println s!"  {label r.priority}   {r.possible} / {r.guaranteed}"

-- Test · remove only the on-site assumption
#eval compareTask visit
#eval compareTask { visit with activity := none }

-- Cell 39
-- Test · fix access, then vary the activity
def trial (task : Option Activity) := { assumeAccess visit with activity := task }

#eval [some Activity.onSite, some .live, none].forM fun task =>
  compareTask (trial task)

-- Cell 41
-- Test · set a hypothetical limit, leaving the original visit intact
def capped := { visit with limitMinutes := some 719 }

#eval (compareOptions capped).feasible
#eval (worldsFor capped).forM fun w => do
  IO.println s!"feasible {keys w} → kept {choose .presence w}"

-- Cell 45
-- Lesson · two general proofs, independent of the visit
theorem softStep {α : Type} (menu : List α) (test : α → Bool)
    (h : menu ≠ []) : eliminateByAspect test menu ≠ [] := by
  unfold eliminateByAspect
  cases menu.filter test with
  | nil => exact h
  | cons first rest => exact List.cons_ne_nil first rest

theorem softChain {α : Type} (menu : List α) (tests : List (α → Bool))
    (h : menu ≠ []) : prioritizeAspects menu tests ≠ [] := by
  induction tests generalizing menu with
  | nil => exact h
  | cons test rest ih => exact ih _ (softStep menu test h)

#print axioms softStep
#print axioms softChain

-- Cell 47
-- Lesson · check the expansion and reuse a library theorem
theorem composed (w : List (String × Features)) :
    choose .presence w = keys (prioritizeAspects w [contact, here]) := rfl

example (c : Channel) (t : Nat) (e : Bool) :
    (offers c .onSite t e).joint = (offers c .onSite t e).presence :=
  onSiteRequiresPresence c t e

#print axioms composed
#print axioms onSiteRequiresPresence
