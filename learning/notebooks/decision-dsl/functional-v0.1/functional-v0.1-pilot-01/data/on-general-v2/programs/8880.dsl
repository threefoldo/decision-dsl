(decision donation-8880
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (contributes-regularly person charity) (words "No, I have my preferred charities and they are not on my list") (evidence E8) (hypothesis "'my preferred charities' may name where he gives when he gives, not regular contributions"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "nope") (evidence E4))
    (target give-nothing (words "No, I have my preferred charities and they are not on my list") (evidence E8)))
  (answer-with most-specific-chain))
