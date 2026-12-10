(decision donation-20731
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (has-given-to person charity) (words "Yes me also donate one year back.") (evidence E10))
    (fact (leaves-undecided person) (words "The persuader never asks the persuadee to donate from the $2 and names no amount; the persuadee states no choice for this task.") (evidence E13))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
