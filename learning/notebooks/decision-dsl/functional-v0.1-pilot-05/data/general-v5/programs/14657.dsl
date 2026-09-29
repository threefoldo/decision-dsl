(decision donation-14657
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person charity) (words "Of course I am always looking to donate to a worthy cause.") (evidence E2) (hypothesis "a statement about the person's giving in general; read strictly it says nothing about this ask, and the fact would then not be written"))
    (fact (interested-in person helping-children-abroad) (words "Yes I have heard of Save the Children, I would be willing to donate to this charity.") (evidence E3))
    (fact (pays-by person task-pay) (words "That sounds great! Makes things even easier. Well count me in!") (evidence E9))
    (fact (asks-for persuader donate-all) (words "Would you be willing to donate $2 today to Save the Children? This is less than the cost of the average cup of coffee!") (evidence E10))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "That sounds great! Makes things even easier. Well count me in!") (evidence E9) (turn 18))
    (target donate-all (words "I would be more then happy to donate $2 to Save the Children.") (evidence E11) (turn 20)))
  (answer-with most-specific-chain))
