(decision donation-9226
  (uses general-v1)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "I have a passion for children.") (evidence E3))
    (fact (contributes-regularly person helping-children) (words "I also take in children that would other wise go without.") (evidence E10) (hypothesis "taking in children is care in her home, not a regular contribution to the same kind of goal as the charity"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I will donate half of my earnings.") (evidence E11)))
  (answer-with most-specific-chain))
