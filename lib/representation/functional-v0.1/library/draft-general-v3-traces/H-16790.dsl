(decision donation-16790
  (uses draft-general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (has-given-to person charity) (words "I always donate most if not all of any money I am offered.") (evidence E12) (hypothesis "'any money I am offered' refers to bonuses and does not name charity as the recipient; 'always' could instead be read as regular giving (contributes-regularly)"))
    (fact (asks-for-some persuader helping-children-abroad) (words "are you interested in donating?") (evidence E3))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
