(decision donation-12126
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-about person minimum-amount) (words "Is there a specific or minimum amount necessary?") (evidence E6))
    (fact (approves person helping-children-abroad) (words "Yes, this sounds good.") (evidence E5))
    (fact (values person helping-children-in-war-zones) (words "I would love if it can go towards children in war-torn regions like Syria.") (evidence E9))
    (fact (has-given-to person helping-children) (words "Yes, I have donated to a few before.") (evidence E3))
    (fact (believes-effective person donate-a-little) (words "That is very good, I can feel better knowing my money is used right.") (evidence E13))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "Yes, $0.10 is correct.") (evidence E15) (turn 20)))
  (answer-with most-specific-chain))
