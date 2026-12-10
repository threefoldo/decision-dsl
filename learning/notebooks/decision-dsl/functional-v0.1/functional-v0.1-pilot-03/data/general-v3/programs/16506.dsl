(decision donation-16506
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (believes-effective person donate-a-little) (words "sounds like a worthy donation") (evidence E6) (hypothesis "'worthy donation' may judge the cause worth supporting rather than that giving achieves it; and it may be withdrawn after she calls it a joke"))
    (fact (has-given-to person charity) (words "once in awhile, not regularly") (evidence E5))
    (fact (asks-for persuader donate-a-little) (words "do you want to donate 1 dollar") (evidence E7) (hypothesis "$1 is half the $2 payment and may not count as a small part"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
