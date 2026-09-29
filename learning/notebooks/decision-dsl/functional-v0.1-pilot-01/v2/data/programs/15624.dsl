(decision donation-15624
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "I do feel a moral obligation.") (evidence E7))
    (fact (spare-only person small-part) (words "I can probably only make a small donation. Is that okay?") (evidence E5) (hypothesis "the small amount is what the person wants to give, not all that is free to spend"))
    (fact (asks-for persuader donate-a-little) (words "don't you feel like you could donate a little more?") (evidence E9))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "Would a donation of $0.05 help out at all?") (evidence E8))
    (target donate-a-little (words "Maybe I could donate $0.10. Will that be better.") (evidence E10)))
  (answer-with most-specific-chain))
