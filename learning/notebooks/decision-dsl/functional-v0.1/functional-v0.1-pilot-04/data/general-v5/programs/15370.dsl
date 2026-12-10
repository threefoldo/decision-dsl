(decision donation-15370
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for-some persuader charity) (words "How much would you like to donate to the charity now? It can be anywhere from .10 to 2.00!") (evidence E2))
    (fact (approves person helping-children-abroad) (words "That sounds like a good cause") (evidence E6) (hypothesis "'a good cause' may state that the person values the goal: (values person helping-children-abroad)"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I would like to donate 1.00") (evidence E3) (turn 4)))
  (answer-with most-specific-chain))
