(decision donation-4955
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (approves person helping-children-abroad) (words "oh yep thats really good") (evidence E6))
    (fact (moved-by-need person helping-children) (words "i love kids i know they need help") (evidence E16))
    (fact (values person helping-children) (words "i love kids i know they need help") (evidence E16))
    (fact (has-given-to person helping-children) (words "i would donate some clothes and some toys for children") (evidence E4) (hypothesis "the sentence says what they would give now, not what they have given before"))
    (fact (pays-by person money) (words "i would donate money too") (evidence E9))
    (fact (names-amount person five-dollars) (words "oh i would donate money too even it 5 dollars") (evidence E8) (hypothesis "'5 dollars' is a loose figure for the whole payment, a choice of donate-all"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "yes i am. i would donate") (evidence E3) (turn 4)))
  (answer-with most-specific-chain))
