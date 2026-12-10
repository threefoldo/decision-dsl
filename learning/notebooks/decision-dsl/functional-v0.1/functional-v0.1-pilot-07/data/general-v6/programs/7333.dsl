(decision donation-7333
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (contributes-regularly person charity) (words "I have other charities that I donate to.") (evidence E6))
    (fact (contributes-regularly person local-relief) (words "And I also like to donate to local relief funds") (evidence E10))
    (fact (asks-for persuader donate-a-little) (words "Please know that even a donation of 0.10 or 0.20 cents would be immensely helpful to the children we serve") (evidence E7))
    (fact (asks-about person helps-us-children) (words "YOu also help children in the US...correct?  That's my understanding") (evidence E3))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "Okay, maybe I can donate .10 cents to this one") (evidence E12) (turn 16)))
  (answer-with most-specific-chain))
