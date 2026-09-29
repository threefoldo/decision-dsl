(decision donation-10246
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "If I had the money that some people have, I would form my own foundation specifically for under privileged children and those in need.") (evidence E5))
    (fact (contributes-regularly person helping-children) (words "I have donated christmas gifts to local Toys for Tots every year.  And a few other local charities specifically for children.") (evidence E3) (hypothesis "the giving is to local children's charities; if the kind is 'local children', Save the Children's work abroad is not of that kind"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
