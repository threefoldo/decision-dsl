(decision donation-8489
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "yes, I enjoy helping children") (evidence E2))
    (fact (considers person donate-a-little) (words "but I would like to contribute a small amount") (evidence E10))
    (fact (small-is-enough person helping-children) (words "Of course, if we all contribute a grain of sand out of a large amount") (evidence E7) (hypothesis "the words may say only that many small gifts together make a large amount, not that the person's own small gift achieves the goal"))
    (fact (gave-example persuader helping-children) (words "I don't have much money but even a small contribution makes me feel proud that I can help children.") (evidence E8))
    (fact (asks-for-some persuader charity) (words "You can donate up to $2 from this tasks profit, how much are you willing to donate?") (evidence E13))
    (fact (approves person save-the-children) (words "that seems very well I congratulate you") (evidence E5))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "I would like to donate 1 dollar") (evidence E14) (turn 14)))
  (answer-with most-specific-chain))
