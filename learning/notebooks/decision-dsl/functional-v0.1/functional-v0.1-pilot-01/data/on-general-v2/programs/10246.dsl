(decision donation-10246
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "Children are the future, and not only that, but they didn't ask to be born, so why should they suffer? They need the best shot and thats up to us to give.") (evidence E9))
    (fact (contributes-regularly person local-childrens-charities) (words "I have donated christmas gifts to local Toys for Tots every year.  And a few other local charities specifically for children.") (evidence E3) (hypothesis "the yearly gifts could be read as covering their giving to children in general, i.e. (contributes-regularly person helping-children), which would rule out giving here"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
