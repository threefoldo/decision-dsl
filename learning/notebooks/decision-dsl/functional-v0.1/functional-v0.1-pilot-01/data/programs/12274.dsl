(decision donation-12274
  (uses general-v1)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (moves-action-later person donate-all) (words "That's okay, I would rather donate online.") (evidence E7) (hypothesis "the plan to donate online may have been dropped once they agreed to 10 cents, in which case nothing is moved outside the setting"))
    (fact (values person helping-children) (words "That's great. It sounds like a really good cause.") (evidence E11) (hypothesis "'a really good cause' may be politeness rather than a goal the persuadee holds"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "I would rather keep my full task payment but I will consider donating online.") (evidence E5))
    (target give-nothing (words "That's okay, I would rather donate online.") (evidence E7))
    (target donate-a-little (words "I'll donate 10 cents") (evidence E9)))
  (answer-with most-specific-chain))
