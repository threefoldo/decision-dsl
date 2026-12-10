(decision donation-19962
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (has-given-to person helping-children) (words "yes i donated") (evidence E6) (hypothesis "present-tense 'i donate that charity' may mean regular giving, which would be contributes-regularly"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-all (words "i will like to donate 50$") (evidence E8))
    (target donate-all (words "yes i donate now") (evidence E10)))
  (answer-with most-specific-chain))
