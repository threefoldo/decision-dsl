(decision donation-14290
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-about person charity-spending) (words "Do you have any info on the way the charity allocates its money?") (evidence E7))
    (fact (asks-for persuader donate-a-little) (words "I want to ask you if you would be interested in donating a small portion of your HIT payment to the charity.") (evidence E6) (hypothesis "turn 15 replaces it with a request for any amount, which would be (asks-for-some persuader helping-children-abroad)"))
    (fact (small-is-enough person helping-children-abroad) (words "I'm sure any amount helps.") (evidence E12))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "I guess I'll go with .15") (evidence E10) (turn 16)))
  (answer-with most-specific-chain))
