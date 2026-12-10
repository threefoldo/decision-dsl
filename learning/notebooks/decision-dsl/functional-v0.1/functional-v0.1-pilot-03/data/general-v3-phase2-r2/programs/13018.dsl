(decision donation-13018
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (spare-only person small-part) (words "It's not as generous as I'd like; but times are tough.") (evidence E6) (hypothesis "'times are tough' may mean none of the payment is free and she gives the $0.50 anyway, rather than that only a small part is free"))
    (fact (needed-for household-earnings essentials) (words "that was 2000.00 a month that was helping to pay on bills. Now I have to try to make it up delivering for Amazon.") (evidence E8))
    (fact (asks-for-some persuader charity) (words "How much would you like to donate to the save the children carity") (evidence E2))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I would like to donate .50,") (evidence E3) (turn 2)))
  (answer-with most-specific-chain))
