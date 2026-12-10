(decision donation-7640
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "Sure I could agree with that, children are the future so we should do what we can to ensure theirs.") (evidence E4))
    (fact (considers person donate-a-little) (words "Ok so how will it work if I decide to done a portion?  The researchers will take care of it?") (evidence E7) (hypothesis "'a portion' is loose wording for any gift, not a small part"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "Very well, I will donate 0.75 of my bonus to the cause") (evidence E14) (turn 16)))
  (answer-with most-specific-chain))
