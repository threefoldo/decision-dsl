(decision donation-8364
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (has-given-to person helping-children) (words "I have made contributions to them before. Actually just last week I sent $20 donation to them!") (evidence E4))
    (fact (moved-by-need person helping-children) (words "And with the new daughter I understand the need more than ever.") (evidence E5))
    (fact (keeps person task-pay) (words "I was actually thinking of keeping this bonus and sending a percentage of my payout at the end of the week. that way I can give them a larger donation.") (evidence E7) (hypothesis "'this bonus' may be something other than the $2 task payment"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "I was actually thinking of keeping this bonus") (evidence E8) (turn 16)))
  (answer-with most-specific-chain))
