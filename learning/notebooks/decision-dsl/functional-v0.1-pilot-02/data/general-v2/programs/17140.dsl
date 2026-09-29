(decision donation-17140
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person charity) (words "After hearing your information, it makes me feel positive to be able to support Save the Children.") (evidence E7) (hypothesis "the words state a feeling roused by the persuader's account ('makes me feel positive to be able to support Save the Children'), not a goal she holds apart from this appeal"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-all (words "I will be happy to donate $2.") (evidence E10)))
  (answer-with most-specific-chain))
