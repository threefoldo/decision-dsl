(decision donation-15746
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (seldom-gives person charity) (words "I usually keep my money to myself.") (evidence E3))
    (fact (believes-effective person donate-a-little) (words "Well then there we have it.") (evidence E18) (hypothesis "'Well then there we have it' may only close the exchange, not accept the persuader's assurance that the money reaches children"))
    (fact (believes-effective person donate-all) (words "Well then there we have it.") (evidence E18) (hypothesis "as for donate-a-little: a closing phrase, not trust in the charity"))
    (fact (moved-by-need person helping-children) (words "That is saddening. Its painful to watch people in other countries struggle to get basic life support") (evidence E9))
    (fact (asks-for-some persuader helping-children) (words "How much do you like to donate to the charity now? Your donation will be directly deducted from your task payment! you won't even miss it!") (evidence E12))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "You can take half of my task payment.") (evidence E13) (turn 12)))
  (answer-with most-specific-chain))
