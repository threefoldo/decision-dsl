(decision donation-13287
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (contributes-regularly person charity) (words "Our family already makes several charitable donations on a monthly basis.") (evidence E10) (hypothesis "the words say the family gives monthly; the person may not be the one who gives"))
    (fact (pays-by person task-pay) (words "Yes, that's true.  It would be a painless way to make a donation.") (evidence E14))
    (fact (asks-for persuader donate-a-little) (words "would you please consider making a small donation now?") (evidence E15))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "Ok, I'll make a donation of $0.20 (twenty cents).  That's 10% of my earnings.") (evidence E16) (turn 20)))
  (answer-with most-specific-chain))
