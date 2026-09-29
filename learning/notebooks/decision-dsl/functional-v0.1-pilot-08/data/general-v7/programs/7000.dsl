(decision donation-7000
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for persuader donate-a-little) (words "Would you help with even a small donation of $1?  Surely that isn't too much to ask?") (evidence E8))
    (fact (asks-about person how-to-give) (words "ahmmp but how?") (evidence E9))
    (fact (rejects person more-information) (words "nope but thanks anyway") (evidence E6))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "oh yeah am willing to gave $1 but how can i do that?") (evidence E10) (turn 14)))
  (answer-with most-specific-chain))
