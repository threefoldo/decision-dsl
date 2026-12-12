import DecisionPrinciples.V1

namespace HappyDB29865
open DecisionDSL.MoodRepair

-- The customer described a bad day, more bad news, and deciding to treat themself.
example : motiveSupport true true = .supported := by decide
example : motiveSupport true false = .possible := by decide
example : motiveSupport false false = .noCue := by decide

-- An analyst's route comparison: both supply the treat and may allow a conversation
-- with staff. Going inside also allows browsing the display. No staff chat is recorded.
def inside : List Activity := [.eatingOrDrinking, .conversation, .browsing]
def window : List Activity := [.eatingOrDrinking, .conversation]


example : distinctivePathways inside window (· == .anticipation) =
    [(.browsing, .anticipation)] := by decide

-- If browsing is equally available, or if only conversation appeals, that
-- explanation can support stopping at the shop but cannot pick between routes.
example : distinctivePathways inside (.browsing :: window) (· == .anticipation) = [] := by decide
example : distinctivePathways inside window (· == .socialConnection) = [] := by decide

-- The same mood goal admits a different activity outside the coffee-shop setting.
example : pathways [.watchingFilm, .conversation] (· == .absorption) =
    [(.watchingFilm, .absorption)] := by decide

-- Reconstruct the route under competing goals, using the same plans as input.
open DecisionDSL.MeansEnd
def insidePlan : Plan String := ⟨"inside", [], inside.map (.opportunity · none)⟩
def windowPlan : Plan String := ⟨"window", [], window.map (.opportunity · none)⟩
#guard pursue [] [.experience .anticipation] [insidePlan, windowPlan] == ["inside"]
#guard pursue [] [.experience .socialConnection] [insidePlan, windowPlan] == ["inside", "window"]

def coffeeReadings := DecisionDSL.Reconstruction.reconstruct [] [insidePlan, windowPlan]
  [(.experience .anticipation, [⟨"Browsing the display could make the treat enjoyable.",
    .hypothesis, "HappyDB 29865: the writer intended a treat and mentioned the display"⟩])]
  "inside"
#guard coffeeReadings.map (fun r => (r.goal, r.fit)) == [
  (.experience .sensoryEnjoyment, .leavesOpen), (.experience .socialConnection, .leavesOpen),
  (.experience .anticipation, .singlesOut)]

-- Unknown access at the window can change the retrospective assessment.
-- Broaden that feature alone; the observed decision stays "inside".
def windowWithDisplay : Plan String :=
  {windowPlan with features := .opportunity .browsing none :: windowPlan.features}
#guard (DecisionDSL.Reconstruction.reconstruct [] [insidePlan, windowWithDisplay] [] "inside").any
  fun r => r.goal == .experience .anticipation && r.fit == .leavesOpen

-- The coworker's offer and the blush belong to the realized episode.
-- Neither field is an argument to motiveSupport or the route comparison.
inductive Route where | inside | driveThrough
structure Encounter where
  coworkerOfferedToPay : Bool
  thankedCoworker : Bool
  reportedBlushing : Bool

def episode : DecisionDSL.Basic.DecisionEpisode Route Encounter :=
  ⟨.inside, some .inside, some ⟨true, true, true⟩⟩

end HappyDB29865
