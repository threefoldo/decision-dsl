(decision donation-8032
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-about person persuader-role) (words "Do you work for this organization?") (evidence E4))
    (fact (asks-about person persuader-tenure) (words "How long have you been helping them get donations?") (evidence E10))
    (fact (asks-about person charity-activities) (words "What exactly does the charity do for the children?") (evidence E6))
    (fact (asks-about person clothing-source) (words "What kind of clothes do they provide? Is it brand new, or do they use donations?") (evidence E8))
    (fact (asks-for persuader donate-a-little) (words "Would you like to make a small donation?") (evidence E11) (hypothesis "the later 'How much can I put you down for?' may replace this request with one that names no amount"))
    (fact (asks-for-some persuader helping-children-abroad) (words "How much can I put you down for?") (evidence E13))
    (fact (worries-too-little person donate-a-little) (words "Is a dollar too small?") (evidence E14) (hypothesis "a dollar is half of the payment and may not be the small part; then the person names an amount none of the options is"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I can help out with a small amount.") (evidence E12) (turn 18)))
  (answer-with most-specific-chain))
