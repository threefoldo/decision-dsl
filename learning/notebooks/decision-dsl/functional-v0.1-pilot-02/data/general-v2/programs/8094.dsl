(decision donation-8094
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (doubts-effect person donate-all) (words "I worry about how much money actually makes it to the children. because of overhead costs and waste.") (evidence E9))
    (fact (doubts-effect person donate-a-little) (words "I worry about how much money actually makes it to the children. because of overhead costs and waste.") (evidence E9))
    (fact (moves-action-later person donate-all) (words "I may still be interested in donating. I just like to research more about the charity.") (evidence E13))
    (fact (moves-action-later person donate-a-little) (words "I may still be interested in donating. I just like to research more about the charity.") (evidence E13) (hypothesis "a small gift from the task payment may still be made now, since no amount is refused outright"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "I would prefer to volunteer my time instead of monetarily. Until I become more comfortable knowing more about the company") (evidence E14)))
  (answer-with most-specific-chain))
