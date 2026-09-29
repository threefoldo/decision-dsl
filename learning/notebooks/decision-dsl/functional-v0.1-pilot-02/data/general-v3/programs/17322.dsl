(decision donation-17322
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (believes-effective person donate-all) (words "I've heard of it. They do great work.") (evidence E2))
    (fact (believes-effective person donate-a-little) (words "I've heard of it. They do great work.") (evidence E2))
    (fact (committed-elsewhere person task-pay) (words "I do need to keep some to pay my bills and feed my kiddos too.") (evidence E10) (hypothesis "'keep some to pay my bills' may refer to her money in general rather than the $2 task payment"))
    (fact (contributes-regularly person charity) (words "But I do donate to a very similar charity monthly.") (evidence E7) (hypothesis "the similar charity may also be for children, so the kind could be helping-children"))
    (fact (small-is-enough person charity) (words "Well I would be willing to do that.") (evidence E12) (hypothesis "she agrees to give a small amount, which may not mean she believes a small amount achieves the goal"))
    (fact (asks-for persuader donate-a-little) (words "But any small amount that you would be able to donate is always greatly appreciated!") (evidence E11) (hypothesis "replaced at turn 15 by an open request for any amount from $0 to $2 (asks-for-some persuader charity)"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I am willing to donate some of the money") (evidence E9) (turn 12))
    (target donate-a-little (words "Well I would be willing to do that.") (evidence E12) (turn 14))
    (target donate-a-little (words "I think 10% would be good.") (evidence E13) (turn 16)))
  (answer-with most-specific-chain))
