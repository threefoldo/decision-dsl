(decision donation-17655
  (uses draft-general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (needed-for task-pay essentials) (words "I wasn't planning on making a donation. I was hoping to use it for my household needs.") (evidence E8) (hypothesis "'household needs' may cover more than essentials"))
    (fact (spare-only person small-part) (words "I can't say that I have much room to spare.") (evidence E11) (hypothesis "'I can't say that I have much room to spare' may mean she has none to spare (none-to-spare task-pay), which would withhold even a small part"))
    (fact (offers-to-match persuader) (words "If you donate an amount today I will match that donation.") (evidence E9))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
