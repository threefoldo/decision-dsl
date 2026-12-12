import DecisionPrinciples.V1

namespace EverydayMotives
open DecisionDSL.MeansEnd

-- Each declaration below a source ID is case data or a checked conclusion.
-- The same imported rules interpret every menu. The observed label is used
-- only on the right of an equality, never to rank the plans.

-- HappyDB 46881. Both alternatives serve dinner. The writer named a favorite
-- restaurant. We model changing plans after hearing the complaint as a response
-- tailored to the partner. The old pizza plan has no recorded such cue.
def restaurant : Plan String := ⟨"favorite restaurant", [], [
  .opportunity .eatingOrDrinking none, .usesPreferenceOf "partner",
  .respondsToConcernOf "partner"]⟩
def pizza : Plan String := ⟨"pizza pickup", [], [.opportunity .eatingOrDrinking none]⟩

example : pursue [] [.experience .sensoryEnjoyment] [restaurant, pizza] =
    ["favorite restaurant", "pizza pickup"] := by decide
example : pursue [] [.offerFavorite "partner"] [restaurant, pizza] =
    ["favorite restaurant"] := by decide
example : pursue [] [.expressCare "partner"] [restaurant, pizza] =
    ["favorite restaurant"] := by decide
-- Same favorite meal by coincidence: preserve food appeal, remove responsiveness.
example : pursue [] [.expressCare "partner"]
    [{restaurant with features := [.opportunity .eatingOrDrinking none, .usesPreferenceOf "partner"]}, pizza] =
    ["favorite restaurant", "pizza pickup"] := by decide
-- Personalizing for someone else does not establish a gesture tailored to the partner.
example : canServe [.respondsToConcernOf "partner", .usesPreferenceOf "someone else"]
    (.expressCare "partner") = false := by decide

-- HappyDB 70494. Compare uses of tickets already offered. An invitation creates
-- an opportunity to converse; neither acceptance nor enjoyment is assumed.
def alone : Plan String := ⟨"go alone", [], []⟩
def invite : Plan String := ⟨"invite old friend", ["extra seat"],
  [.opportunity .conversation (some "old friend")]⟩
def inviteOther : Plan String := ⟨"invite another guest", ["extra seat"],
  [.opportunity .conversation (some "another guest")]⟩

example : canServe invite.features (.connectWith "old friend") = true := by decide
example : pursue ["extra seat"] [.connectWith "old friend"] [alone, invite] =
    ["invite old friend"] := by decide
example : pursue [] [.connectWith "old friend"] [alone, invite] = ["go alone"] := by decide
example : pursue ["extra seat"] [] [alone, invite] = ["go alone", "invite old friend"] := by decide
-- The second guest is a counterfactual. General company and reconnecting with
-- this friend have different implications when both invitations are feasible.
example : pursue ["extra seat"] [.experience .socialConnection] [invite, inviteOther] =
    ["invite old friend", "invite another guest"] := by decide
example : pursue ["extra seat"] [.connectWith "old friend"] [inviteOther, invite] =
    ["invite old friend"] := by decide

-- HappyDB 69657. The home screening and the alternative film are hypothetical.
-- Interest in leaving home before the choice is inferred from the later account.
def cinema : Plan String := ⟨"The Circle out", [], [
  .changesSetting, .opportunity .watchingFilm none, .includesItem "The Circle"]⟩
def home : Plan String := ⟨"The Circle at home", [], [
  .opportunity .watchingFilm none, .includesItem "The Circle"]⟩
def otherFilm : Plan String := ⟨"other film out", [], [
  .changesSetting, .opportunity .watchingFilm none, .includesItem "other film"]⟩

example : pursue [] [.experience .absorption] [cinema, home] =
    ["The Circle out", "The Circle at home"] := by decide
example : pursue [] [.changeOfScene] [cinema, home] = ["The Circle out"] := by decide
example : pursue [] [.changeOfScene] [cinema, home, otherFilm] =
    ["The Circle out", "other film out"] := by decide
example : pursue [] [.changeOfScene, .enjoyItem "The Circle"] [cinema, home, otherFilm] =
    ["The Circle out"] := by decide

-- Now reason backwards. Generate the single goals from the menus, replay each
-- one forward, and compare to the recorded decision only at the last step.
open DecisionDSL.Reconstruction DecisionDSL.Basic
def dinnerEvidence : List (Goal × List (Claim String)) := [
  (.offerFavorite "partner", [⟨"He said he wanted to cheer her with her favorite dinner.",
    .reportedReason, "HappyDB 46881"⟩]),
  (.expressCare "partner", [⟨"He changed the pizza plan after hearing her concern.",
    .observation, "HappyDB 46881"⟩, ⟨"He intended the change to communicate care.",
    .hypothesis, "analyst reading"⟩])]

def dinnerReadings := reconstruct [] [restaurant, pizza] dinnerEvidence "favorite restaurant"
#guard dinnerReadings.map (fun r => (r.goal, r.fit)) == [
  (.experience .sensoryEnjoyment, .leavesOpen), (.offerFavorite "partner", .singlesOut),
  (.expressCare "partner", .singlesOut)]
def guestReadings := reconstruct ["extra seat"] [alone, invite, inviteOther]
  [(.connectWith "old friend", [⟨"The writer described a chance to reconnect.",
    .reportedReason, "HappyDB 70494"⟩])] "invite old friend"
#guard guestReadings.map (fun r => (r.goal, r.fit)) == [
  (.experience .socialConnection, .narrows), (.connectWith "old friend", .singlesOut),
  (.connectWith "another guest", .conflicts)]
def movieReadings := reconstruct [] [cinema, home, otherFilm]
  [(.changeOfScene, [⟨"The writer enjoyed going out; anticipating this is inferred.",
    .hypothesis, "HappyDB 69657"⟩])] "The Circle out"
#guard movieReadings.map (fun r => (r.goal, r.fit)) == [
  (.changeOfScene, .narrows), (.experience .absorption, .leavesOpen),
  (.enjoyItem "The Circle", .narrows), (.enjoyItem "other film", .conflicts)]

end EverydayMotives
