(decision donation-19016
  (uses draft-general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "ok. that sounds legitimate to me. I want to help children and make my money go to good use.") (evidence E19))
    (fact (small-is-enough person helping-children) (words "but I think 0.30 cents is adequate to help out some of the children.") (evidence E17))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I am definitely making a donation to help them of 0.30 cents.") (evidence E13))
    (target donate-a-little (words "but I think 0.30 cents is adequate to help out some of the children.") (evidence E17)))
  (answer-with most-specific-chain))
