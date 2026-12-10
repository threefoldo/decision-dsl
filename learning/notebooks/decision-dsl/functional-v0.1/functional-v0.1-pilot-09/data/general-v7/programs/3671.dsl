(decision donation-3671
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "Education, health and safety are key points that I think are very important to the less fortunate children overseas.") (evidence E3))
    (fact (asks-for-some persuader helping-children) (words "Would you be willing to donate? 77 cents shelters a refugee for a day") (evidence E7))
    (fact (has-given-to person charity) (words "I have donated to The Hunger Project, in which they seek to mobilize permanent programs to end world hunger.") (evidence E6))
    (fact (asks-about person how-to-pay) (words "So how do I donate the $1.54 to that certain charity? Does it give me an option once we're done here?") (evidence E11))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "I will donate $1.54!") (evidence E8) (turn 12)))
  (answer-with most-specific-chain))
