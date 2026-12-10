(decision donation-14065
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (doubts-effect person donate-all) (words "I just typically have concerns on where the money actually goes with them.") (evidence E6) (hypothesis "the concern is stated as a general habit ('typically'); after the persuader's answers the person agrees to .15, so the doubt may not stand at the end"))
    (fact (doubts-effect person donate-a-little) (words "I just typically have concerns on where the money actually goes with them.") (evidence E6) (hypothesis "the concern is stated as a general habit ('typically'); after the persuader's answers the person agrees to .15, so the doubt may not stand at the end"))
    (fact (asks-about person organization-history) (words "Do you know how long the organization has been around?") (evidence E13))
    (fact (asks-about person children-helped) (words "And do they have an estimated number of children they have helped?") (evidence E14))
    (fact (asks-about person countries-served) (words "How many countries?") (evidence E15))
    (fact (asks-about person suggested-amount) (words "But how much are you thinking we should donate?") (evidence E7))
    (fact (asks-for persuader donate-a-little) (words "I'd say .15 cents from both of us should be fair.") (evidence E9))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "Okay, I think .15 cents sounds fair.") (evidence E11) (turn 8)))
  (answer-with most-specific-chain))
