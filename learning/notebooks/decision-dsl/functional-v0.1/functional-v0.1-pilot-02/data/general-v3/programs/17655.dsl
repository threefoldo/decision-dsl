(decision donation-17655
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (needed-for task-pay essentials) (words "I wasn't planning on making a donation. I was hoping to use it for my household needs.") (evidence E8) (hypothesis "by turn 20 she asks about giving ten cents, so only most of the payment may be needed"))
    (fact (asks-for-some persuader charity) (words "Would you be interested in donating some or all of the money you would be getting from this task today?") (evidence E7))
    (fact (offers-to-match persuader) (words "Like I said I will match whatever you decide to donate, which could be up to $2.00 each.") (evidence E14))
    (fact (values person helping-children) (words "I'd heard something about that. Many are suffering there.") (evidence E13) (hypothesis "an acknowledgement that children are suffering, not a stated concern for the goal"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "I wasn't planning on making a donation. I was hoping to use it for my household needs.") (evidence E8) (turn 14)))
  (answer-with most-specific-chain))
