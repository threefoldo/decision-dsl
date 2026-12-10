(decision donation-15125
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for-some persuader helping-children) (words "How much do you like to donate to the charity now? Your donation will be directly deducted from your task payment.") (evidence E10) (hypothesis "turn 13 asks for the amount within the 10 cents already proposed, so the standing request is still donate-a-little (asks-for, E4)"))
    (fact (spare-only person small-part) (words "I can manage that for children.") (evidence E7) (hypothesis "'I can manage that' says only that this amount is affordable, not that more is not"))
    (fact (contributes-regularly person animal-welfare) (words "I am very active with animal charities. I find that fullfilling.") (evidence E8) (hypothesis "her animal giving limits what goes to this charity (committed-elsewhere), or is only self-presentation"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "Yes, I will donate 10 cents.") (evidence E6) (turn 8))
    (target donate-a-little (words "I will donate 10 cents.") (evidence E11) (turn 14)))
  (answer-with most-specific-chain))
