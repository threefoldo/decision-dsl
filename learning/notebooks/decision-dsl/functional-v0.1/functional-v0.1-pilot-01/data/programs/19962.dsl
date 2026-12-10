(decision donation-19962
  (uses general-v1)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (contributes-regularly person helping-children) (words "yes i know about that charity i donate that charity.") (evidence E3) (hypothesis "the tense may be a slip: the words may state one past gift rather than regular giving"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-all (words "i will like to donate 50$") (evidence E9))
    (target donate-all (words "yes i donate now") (evidence E11)))
  (answer-with most-specific-chain))
