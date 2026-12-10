(decision donation-15624
  (uses general-v1)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "I do feel a moral obligation.") (evidence E10) (hypothesis "agreeing to the persuader's 'moral obligation' may be going along with the persuader rather than a goal the persuadee holds"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I can probably only make a small donation. Is that okay?") (evidence E8))
    (target donate-a-little (words "Would a donation of $0.05 help out at all?") (evidence E11))
    (target donate-a-little (words "Maybe I could donate $0.10. Will that be better.") (evidence E13)))
  (answer-with most-specific-chain))
