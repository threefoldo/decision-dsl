(decision donation-12522
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "Save the Children is also a great cause.") (evidence E9) (hypothesis "'a great cause' may be politeness toward the persuader's choice rather than a goal the persuadee holds"))
    (fact (contributes-regularly person helping-foster-children) (words "Yes, I am donating money and time. And I'm also going to run! The charity benefits kids in foster care.") (evidence E3) (hypothesis "the words state current giving for this weekend's fun-run; regular giving is not stated"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
