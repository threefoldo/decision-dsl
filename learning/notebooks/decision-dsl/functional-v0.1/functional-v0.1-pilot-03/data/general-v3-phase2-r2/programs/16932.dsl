(decision donation-16932
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for persuader donate-all) (words "2$ would be fantastic and would make a kids day.") (evidence E8) (hypothesis "he never answered the $2 request directly and left, so it may not be a request he answered"))
    (fact (takes persuader donate-all) (words "yessir i have") (evidence E15))
    (fact (same-situation persuader person) (words "Are you donating all your pay for this hit?") (evidence E14) (hypothesis "'your pay for this hit' assumes the persuader is paid like him; the persuader said 'there is no bonus', so their pay may differ"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "I think I can donate some . Why not") (evidence E7) (turn 10)))
  (answer-with most-specific-chain))
