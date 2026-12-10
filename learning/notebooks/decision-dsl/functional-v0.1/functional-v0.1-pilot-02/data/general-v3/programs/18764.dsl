(decision donation-18764
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for-some persuader charity) (words "Are you interested in donating?") (evidence E2))
    (fact (contributes-regularly person helping-children) (words "Yes I do a few times per year.") (evidence E4) (hypothesis "the answer covers donating in general, not children's charity; then the goal is charity"))
    (fact (believes-effective person donate-a-little) (words "Yes I have heard that. They do much good.") (evidence E6))
    (fact (believes-effective person donate-all) (words "Yes I have heard that. They do much good.") (evidence E6))
    (fact (believes-effective person donate-a-little) (words "Me too.") (evidence E8) (hypothesis "'Me too' agrees that the reports are clear and trustworthy, which is about the organisation's honesty rather than whether a gift achieves its goal"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "Yes I am.") (evidence E3) (turn 4))
    (target donate-a-little (words "I will donate 1 dollar to the charity.") (evidence E9) (turn 12))
    (target donate-a-little (words "I will donate 1 dollar") (evidence E13) (turn 20)))
  (answer-with most-specific-chain))
