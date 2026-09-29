(decision donation-6831
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-those-in-need) (words "every little bit counts towards helping those in need") (evidence E10))
    (fact (values person charity) (words "Yes this is a very cool way to give back") (evidence E8) (hypothesis "'a very cool way to give back' may praise the task format, not state a goal"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "No problem at all!") (evidence E12)))
  (answer-with most-specific-chain))
