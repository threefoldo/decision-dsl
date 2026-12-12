import DecisionPrinciples.V1

-- Historical entry points. Canonical data-only cases: lib/decision-principles/studies/requirements/Examples.lean.
namespace Appointment

-- Illustrative decision: "I need to be there by 9:00."
inductive Service where
  | express | localBus | shuttle
  deriving DecidableEq, Repr

def chooseService (deadline : Nat) (arrival : Service → Option Nat) : Option Service :=
  DecisionDSL.chooseByRequirement [.express, .localBus, .shuttle] fun service =>
    (arrival service).map (fun minutes => decide (minutes ≤ deadline))

-- Scheduled arrival times in minutes after midnight.
def arrivals : Service → Option Nat
  | .express => some (8 * 60 + 50)
  | .localBus => some (9 * 60 + 10)
  | .shuttle => some (9 * 60 + 20)

#guard chooseService (9 * 60) arrivals == some .express
-- A later deadline leaves two services eligible. An unknown rival also leaves the choice open.
#guard chooseService (9 * 60 + 15) arrivals == none
#guard chooseService (9 * 60) (fun s => if s == .shuttle then none else arrivals s) == none
#guard chooseService (9 * 60) (fun s =>
  if s == .localBus then some (8 * 60 + 55)
  else if s == .express then some (9 * 60 + 5) else arrivals s) == some .localBus
#eval chooseService (9 * 60) arrivals

end Appointment
