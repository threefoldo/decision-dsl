(decision donation-11891
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (leaves-undecided person) (words "Same with money. How many people do you know who talk about what they would do with an extra $1,000/month") (evidence E15))
    (fact (asks-for-some persuader helping-children-abroad) (words "commit to a number between $0 and ALL") (evidence E14) (hypothesis "the demand is for any number from $0 to all, so it may ask only for a stated choice, not for a gift"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
