import DecisionPrinciples.V1

open DecisionDSL DecisionDSL.Reconstruction

namespace TaskDonation
-- Giving any positive number of cents acts via the task; zero defers. The
-- speaker said they wanted to review the charity site with their daughter.
def amounts := List.range 201
-- Compare the stated occasion to the immediate venue. Unknown joint review
-- cannot overcome the known channel mismatch. The counterfactual removes it.
def couldFulfil : List (String × Bool) := [("task payment", false)]
#guard assess amounts 0 (choosePreserving amounts
  (fun n => if n == 0 then .defer else .act "task payment")
  (fun venue => couldFulfil.lookup venue)).toList == .singlesOut
#guard choosePreserving amounts (fun n => if n == 0 then .defer else .act "task payment")
  (fun _ => some true) == none
#guard choosePreserving amounts (fun n => if n == 0 then .defer else .act "task payment")
  (fun _ => none) == none
end TaskDonation

namespace ReviewDonation
-- Donation 19183. The source supports postponing commitment pending a review.
-- A completed review removes the timing reason and need not cause a donation.
def menu := ["commit now", "leave open"]
-- The observed menu distinguishes the immediate commitment from deferral.
#guard assess menu "leave open" (choosePreserving menu (fun a => if a == "commit now" then .act () else .defer)
  (fun _ => some false)).toList == .singlesOut
#guard choosePreserving menu (fun a => if a == "commit now" then .act () else .defer) (fun _ => some true) == none
#guard choosePreserving menu (fun a => if a == "commit now" then .act () else .defer) (fun _ => none) == none
end ReviewDonation

namespace Appointment
-- Authored transfer example. Minutes after midnight and stated deadline.
def menu := ["express", "local", "shuttle"]
def arrivals : List (String × Nat) := [("express",530), ("local",550), ("shuttle",560)]
#guard chooseByRequirement menu (fun s => (arrivals.lookup s).map (· ≤ 540)) == some "express"
#guard chooseByRequirement menu (fun s => (arrivals.lookup s).map (· ≤ 555)) == none
#guard chooseByRequirement menu (fun s => ((arrivals.take 2).lookup s).map (· ≤ 540)) == none
def revisedArrivals := [("express",545), ("local",535), ("shuttle",560)]
#guard chooseByRequirement menu (fun s => (revisedArrivals.lookup s).map (· ≤ 540)) == some "local"
end Appointment
