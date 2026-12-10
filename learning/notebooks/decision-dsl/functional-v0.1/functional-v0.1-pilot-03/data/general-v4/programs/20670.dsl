(decision donation-20670
  (uses general-v4)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for-some persuader helping-children) (words "Would you like to donate?") (evidence E10))
    (fact (asks-about person persuader-giving) (words "Okay, totally how much you donate charity?") (evidence E5))
    (fact (has-given-to persuader charity) (words "I approximately donate 30 dollars.") (evidence E6))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "Yes, I like to donate.") (evidence E11) (turn 16)))
  (answer-with most-specific-chain))
