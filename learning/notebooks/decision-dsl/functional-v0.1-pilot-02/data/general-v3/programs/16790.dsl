(decision donation-16790
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for-some persuader charity) (words "Not any specific amount, anything can be good, no matter small or big.") (evidence E5))
    (fact (believes-effective person donate-all) (words "From what I have seen about Save the Children I've always been impressed with the work they do.") (evidence E7) (hypothesis "impressed with the charity's work in general, not a belief about this particular gift"))
    (fact (believes-effective person donate-a-little) (words "From what I have seen about Save the Children I've always been impressed with the work they do.") (evidence E7) (hypothesis "impressed with the charity's work in general, not a belief about this particular gift"))
    (fact (has-given-to person charity) (words "I always donate most if not all of any money I am offered.") (evidence E12) (hypothesis "stated about bonus money offered to her; may describe a habit with bonuses only"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "Yes, I would be happy to donate to that charity.") (evidence E16) (turn 6)))
  (answer-with most-specific-chain))
