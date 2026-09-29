(decision donation-17383
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (needed-for task-pay buying-blocks-for-a-child) (words "It would take away from me buying blocks for a child in the USA who don't have money to buy anything.") (evidence E15) (hypothesis "'take away from me buying blocks' may refer to the person's money in general rather than this task pay, or be a stated wish to help a nearby child instead of an earmark"))
    (fact (puts-first person keeping-earnings) (words "I would like to keep my earnings.") (evidence E13) (hypothesis "the words state a wish to keep the earnings, not an ordering over other goals"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "At this point in my life, I am unable to give a donation to Save the Children.") (evidence E5))
    (target give-nothing (words "I just don't want to donate anything.") (evidence E9)))
  (answer-with most-specific-chain))
