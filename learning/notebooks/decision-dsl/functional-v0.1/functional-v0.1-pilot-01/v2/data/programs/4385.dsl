(decision donation-4385
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "I am learning quickly the importance of it and one dollar. Just one dollar can make a difference to these kids.") (evidence E4))
    (fact (asks-for persuader donate-a-little) (words "I will donate if you will. Are you also willing to give up part of your payment as well? If so, then you can count me in for $1.") (evidence E5))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I will give a dollar.") (evidence E7)))
  (answer-with most-specific-chain))
