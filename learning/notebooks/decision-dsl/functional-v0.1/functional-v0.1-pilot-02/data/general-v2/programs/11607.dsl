(decision donation-11607
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (has-given-to person helping-children) (words "I used to donate to them.") (evidence E3) (hypothesis "'used to' may mean she stopped giving to them, for a reason not given"))
    (fact (values person helping-children) (words "That is super important work, obviously.") (evidence E6))
    (fact (values person charity) (words "that's good to hear. they sound like a good charity to donate to") (evidence E11) (hypothesis "approval of this charity as a place to donate may not become a gift from this payment"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
