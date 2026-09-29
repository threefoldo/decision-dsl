(decision donation-13762
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for-some persuader charity) (words "great.then you also want to donate money?") (evidence E4) (hypothesis "the persuader's question asks what she wants, not for a gift; no charity or amount is ever named"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "Yes.") (evidence E5) (turn 4)))
  (answer-with most-specific-chain))
