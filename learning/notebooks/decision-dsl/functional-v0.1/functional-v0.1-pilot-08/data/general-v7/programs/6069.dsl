(decision donation-6069
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person charity) (words "I feel like donating is a good idea") (evidence E2) (hypothesis "approval of donating in the abstract, not a goal the person values: (approves person donating)"))
    (fact (asks-about person persuader-gift) (words "I can most certainly donate to help the starving children how much would you donate?") (evidence E7))
    (fact (considers person donate-a-little) (words "Any little money helps the starving children. I think that I would donate 1.50.") (evidence E9))
    (fact (asks-for-some persuader helping-children) (words "So can I count on you to help out some starving children?") (evidence E6))
    (fact (small-is-enough person helping-children) (words "Any little money helps the starving children. I think that I would donate 1.50.") (evidence E9) (hypothesis "only that a little contributes, not that a small amount is enough; then (believes-effective person donate-a-little) instead"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "I can most certainly donate to help the starving children how much would you donate?") (evidence E7) (turn 10))
    (target donate-a-little (words "Well that is what I will donate then.") (evidence E10) (turn 14)))
  (answer-with most-specific-chain))
