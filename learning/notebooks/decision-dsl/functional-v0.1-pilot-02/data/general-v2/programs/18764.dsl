(decision donation-18764
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (contributes-regularly person helping-children) (words "Yes I do a few times per year.") (evidence E4) (hypothesis "'a few times per year' may answer 'Do you frequently donate?' about charity in general rather than children's charity (kind charity)"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I will donate 1 dollar to the charity.") (evidence E9))
    (target donate-a-little (words "I will donate 1 dollar") (evidence E13)))
  (answer-with most-specific-chain))
