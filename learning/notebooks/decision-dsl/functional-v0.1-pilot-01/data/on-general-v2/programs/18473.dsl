(decision donation-18473
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "Im glad to help the children.") (evidence E12))
    (fact (needed-for task-pay essentials) (words "I'm kind of broke right now") (evidence E9) (hypothesis "'kind of broke right now' may be a line against the $2 request, not a statement that the pay is needed for essentials"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "Would .50 be ok?") (evidence E7))
    (target donate-a-little (words "but I could go up to a dollar.") (evidence E10)))
  (answer-with most-specific-chain))
