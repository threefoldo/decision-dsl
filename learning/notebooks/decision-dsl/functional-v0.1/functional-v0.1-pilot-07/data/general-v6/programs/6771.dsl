(decision donation-6771
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (believes-effective person donate-a-little) (words "I know it will.") (evidence E14))
    (fact (gave-example persuader helping-children) (words "Thanks, I will be donating a dollar as well at the end of the task") (evidence E15) (hypothesis "the persuader states a gift they will make, not one already given"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "I would like to donate 1 dollar.") (evidence E12) (turn 16)))
  (answer-with most-specific-chain))
