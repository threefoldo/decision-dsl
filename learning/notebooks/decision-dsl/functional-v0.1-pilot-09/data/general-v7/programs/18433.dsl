(decision donation-18433
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for-some persuader helping-children) (words "maybe we could take our earnings from the task and mmake  donation to Save the Children") (evidence E4))
    (fact (asks-about person amount) (words "how much are you looking to donate?") (evidence E5))
    (fact (values person doing-good) (words "just trying to do something decent with my self.") (evidence E10))
    (fact (approves person helping-even-a-little) (words "exactly.") (evidence E13))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "lets do it.") (evidence E7) (turn 8)))
  (answer-with most-specific-chain))
