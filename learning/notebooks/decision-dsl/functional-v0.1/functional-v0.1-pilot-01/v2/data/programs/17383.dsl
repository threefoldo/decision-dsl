(decision donation-17383
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (none-to-spare person task-pay) (words "At this point in my life, I am unable to give a donation to Save the Children.") (evidence E5) (hypothesis "'unable' may be a polite refusal, not a lack of spare pay"))
    (fact (keeps person task-pay) (words "I would like to keep my earnings.") (evidence E10))
    (fact (needed-for task-pay buying-blocks-for-a-child) (words "It would take away from me buying blocks for a child in the USA who don't have money to buy anything.") (evidence E11) (hypothesis "the use may be named after the refusal as a justification, not as what the earnings were meant for"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "I just don't want to donate anything.") (evidence E8)))
  (answer-with most-specific-chain))
