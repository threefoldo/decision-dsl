(decision donation-17717
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-about person persuader-giving) (words "you will donate in todays charity? or i just have to donate?") (evidence E9))
    (fact (asks-about person persuader-giving) (words "Do you ever give a charity to another organization?") (evidence E14))
    (fact (gave-example persuader helping-children) (words "1$ from the 2$ they mentioned?") (evidence E12))
    (fact (takes persuader donate-a-little) (words "1$ from the 2$ they mentioned?") (evidence E12))
    (fact (offers-to-match persuader) (words "I'm supposed to also ask you to choose an amount I will match whatever you choose.") (evidence E10))
    (fact (has-given-to person cancer-research) (words "i have donated to a cancer research group.") (evidence E17))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "ok i will donate $1 today.") (evidence E16) (turn 16)))
  (answer-with most-specific-chain))
