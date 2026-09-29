(decision donation-20403
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (has-given-to person charity) (words "Yes, I don't have a lot to give, but I try to give when I can.") (evidence E10))
    (fact (approves person save-the-children) (words "That is a very worthy charity.") (evidence E3))
    (fact (moved-by-need person helping-children) (words "I do agree.  It is terrible some of the conditions that children are born into.") (evidence E5))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-all (words "I would donate all of my payment.") (evidence E12) (turn 18)))
  (answer-with most-specific-chain))
