(decision donation-13245
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person charity) (words "That sounds like a great charity.") (evidence E3))
    (fact (none-to-spare person task-pay) (words "I would like to as well, but feel now is not the best time for me financially.") (evidence E4) (hypothesis "the words speak of her finances in general; the $2 payment itself may not be what she has none of"))
    (fact (asks-for persuader donate-a-little) (words "You know that even .25 could go a long way.") (evidence E6))
    (fact (moves-action-later person donate-all) (words "I agree with that mentality though, we can accomplish much with little. I hope to play my part in the future in this.") (evidence E10))
    (fact (moves-action-later person donate-a-little) (words "I agree with that mentality though, we can accomplish much with little. I hope to play my part in the future in this.") (evidence E10))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "I would have to give $0 right now.") (evidence E8)))
  (answer-with most-specific-chain))
