(decision donation-16932
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (takes persuader donate-all) (words "yessir i have") (evidence E15) (hypothesis "he may not believe the claim; he left right after it"))
    (fact (same-situation persuader person) (words "Are you donating all your pay for this hit?") (evidence E14) (hypothesis "asking whether the persuader gives all their pay may probe motive, not treat the persuader as a peer in the same task"))
    (fact (asks-for persuader donate-all) (words "2$ would be fantastic and would make a kids day.") (evidence E8))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "I think I can donate some . Why not") (evidence E7) (turn 10)))
  (answer-with most-specific-chain))
