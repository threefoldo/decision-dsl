import Std

namespace DecisionDSL.MoodRepair

/-- How much the supplied context supports considering mood repair as a motive.
Even the strongest case here is an inference about intent. -/
inductive Support where
  | noCue | possible | supported
  deriving DecidableEq, Repr

def motiveSupport (reportedLowMood intendedSelfTreat : Bool) : Support :=
  match reportedLowMood, intendedSelfTreat with
  | true, true => .supported
  | false, false => .noCue
  | _, _ => .possible

/-- Common ways of seeking a pleasant experience. Which ones appeal is personal. -/
inductive Activity where
  | conversation | watchingFilm | eatingOrDrinking | browsing
  deriving DecidableEq, Repr

inductive Benefit where
  | socialConnection | absorption | sensoryEnjoyment | anticipation
  deriving DecidableEq, Repr

def typicalBenefits : Activity → List Benefit
  | .conversation => [.socialConnection]
  | .watchingFilm => [.absorption]
  | .eatingOrDrinking => [.sensoryEnjoyment]
  | .browsing => [.anticipation, .sensoryEnjoyment]

/-- Explain an option through the activities the actor could anticipate and the
experiences they might value. Each pair is a possible reason, not a utility score.
Later events are intentionally absent from the inputs. -/
def pathways (opportunities : List Activity) (appeals : Benefit → Bool) :
    List (Activity × Benefit) :=
  opportunities.eraseDups.flatMap fun activity =>
    ((typicalBenefits activity).filter appeals).map fun benefit => (activity, benefit)

/-- Shared benefits can explain choosing the setting (e.g. stopping for a treat).
Only opportunities specific to a route can distinguish it from another route. -/
def distinctivePathways (option rival : List Activity) (appeals : Benefit → Bool) :=
  (pathways option appeals).filter fun path => !(pathways rival appeals).contains path

end DecisionDSL.MoodRepair
