(decision donation-18143
  (uses general-v4)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for-some persuader helping-children) (words "How much would you like to donate? (I think you have to put the exact amount for it to register.)") (evidence E12))
    (fact (asks-about person charity-reputation) (words "Do they have a good reputation?") (evidence E6))
    (fact (asks-about person volunteer-need) (words "I wonder if they need volunteers too") (evidence E11) (hypothesis "'I wonder' may be idle musing about another way to help rather than a question"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "I think I will.") (evidence E10) (turn 12))
    (target donate-a-little (words "I'll do half, so $.15") (evidence E13) (turn 14)))
  (answer-with most-specific-chain))
