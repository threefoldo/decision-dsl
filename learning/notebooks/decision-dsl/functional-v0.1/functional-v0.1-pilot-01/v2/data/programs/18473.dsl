(decision donation-18473
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (spare-only person small-part) (words "but I could go up to a dollar.") (evidence E8) (hypothesis "the spare money of turn 8 may be the person's money in general rather than a part of the task pay; $1 is half of the pay, which may not count as small"))
    (fact (values person helping-children) (words "Im glad to help the children.") (evidence E9))
    (fact (asks-for persuader donate-all) (words "Would you consider making it an even $2.00? That's cheaper than a cup of coffee.") (evidence E6))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "but I could go up to a dollar.") (evidence E8)))
  (answer-with most-specific-chain))
