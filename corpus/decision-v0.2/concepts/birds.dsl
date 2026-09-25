(decision-model
 bird-expectations
 (version "decision-v0.2")
 (dimension flight-capability "Flight capability at the described time" (nominal yes no))
 (dimension wings "Possession of wings at the described time" (nominal yes no))
 (domain
  locomotion
  (dimensions flight-capability)
  (basis "Restricted capability description, no metric"))
 (domain morphology (dimensions wings) (basis "Restricted morphology; separability stipulated"))
 (space animals (domains locomotion morphology) (regions finite-boxes))
 (property flying locomotion (in animals) (box (flight-capability (set yes))))
 (property not-flying locomotion (in animals) (box (flight-capability (set no))))
 (property winged morphology (in animals) (box (wings (set yes))))
 (concept animal (in animals) (boundary ?) (parents) (typical) (basis "Authored taxonomy"))
 (concept
  bird
  (in animals)
  (boundary ?)
  (parents animal)
  (typical (flying yes) (winged yes))
  (basis "Typical properties do not define necessary bird membership"))
 (concept
  penguin
  (in animals)
  (boundary ?)
  (parents bird)
  (typical (flying no) (winged yes))
  (basis "More specific flight expectation; still a bird"))
 (bind
  initial
  (description
   animals
   (about "animal A" "t0" "fixture identifies a bird")
   (claims bird)
   (values (flight-capability ?) (wings ?))))
 (bind identified (call identify initial penguin (text "Later identification of the same animal at t0")))
 (bind observed (call refine not-flying initial (text "Direct evidence of inability to fly at t0")))
 (bind
  conflicting
  (call refine flying observed (text "Incompatible report for the same capability and time")))
 (query bird-default (call expect initial flying))
 (query penguin-default (call expect identified flying))
 (query remains-bird (call is-a identified bird))
 (query remains-animal (call is-a identified animal))
 (query geometric-membership (call assess bird identified))
 (query observation-defeats-default (call expect observed flying))
 (query observed-still-bird (call is-a observed bird))
 (query conflicting-evidence (call assess flying conflicting))
 (query original-unchanged (call assess flying initial))
 (query revised-description (call assess flying observed)))
