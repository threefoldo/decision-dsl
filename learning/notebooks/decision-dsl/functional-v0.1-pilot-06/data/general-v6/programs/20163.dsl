(decision donation-20163
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for-some persuader helping-children) (words "you willing to donate save the children charity") (evidence E5))
    (fact (names-amount person ten-dollars) (words "I would donate $10.00") (evidence E8) (hypothesis "the $10.00 is meant within the task and stands for the whole $2: a target 'donate-all' instead"))
    (fact (contributes-regularly person charity) (words "I donate regularly already") (evidence E10))
    (fact (gave-example persuader helping-children) (words "I will plan to donate $15") (evidence E15))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "Yes I would donate to them") (evidence E6) (turn 10)))
  (answer-with most-specific-chain))
