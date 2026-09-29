(decision donation-6919
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (has-given-to person charity) (words "ok i am a big supporter of charities.") (evidence E2) (hypothesis "'supporter' may mean approving of charities rather than having given to them"))
    (fact (values person helping-children) (words "that sounds like a great cause.") (evidence E5) (hypothesis "'a great cause' may be approval of this charity rather than a goal the person holds"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
