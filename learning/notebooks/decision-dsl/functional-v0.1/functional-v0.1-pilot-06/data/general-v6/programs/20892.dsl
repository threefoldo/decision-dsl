(decision donation-20892
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (has-given-to person helping-children) (words "I do sometimes") (evidence E6))
    (fact (values person helping-children) (words "Yes children should have access to healthcare and basics needs") (evidence E8))
    (fact (moved-by-need person helping-children) (words "Specially kids in need.There are some living in very bad conditions") (evidence E12))
    (fact (approves person helping-children-abroad) (words "They do an awesome labor") (evidence E4))
    (fact (gave-example persuader helping-children) (words "I give each end of the year $ 100 in the help of these children") (evidence E10))
    (fact (leaves-undecided person) (words "The persuader never asks the persuadee to donate from the $2 and names no amount; the persuadee states no choice for this task.") (evidence E15))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
