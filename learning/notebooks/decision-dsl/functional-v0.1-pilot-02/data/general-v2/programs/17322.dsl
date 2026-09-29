(decision donation-17322
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (spare-only person small-part) (words "I do need to keep some to pay my bills and feed my kiddos too.") (evidence E10) (hypothesis "'keep some' does not size the part she keeps; the part free to give may be most of the payment rather than a small part"))
    (fact (contributes-regularly person charity) (words "But I do donate to a very similar charity monthly.") (evidence E7))
    (fact (asks-for persuader donate-a-little) (words "But any small amount that you would be able to donate is always greatly appreciated!") (evidence E11) (hypothesis "the persuader's later question at turn 15 ('any amount from $0 to all your payment') may replace it as the standing request; that question names no single option"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "Well I would be willing to do that.") (evidence E12))
    (target donate-a-little (words "I think 10% would be good.") (evidence E13)))
  (answer-with most-specific-chain))
