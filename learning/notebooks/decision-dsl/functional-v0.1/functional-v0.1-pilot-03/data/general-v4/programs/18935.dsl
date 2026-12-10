(decision donation-18935
  (uses general-v4)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (contributes-regularly person charity) (words "I donate to breast cancer awareness, red cross and some locale charities") (evidence E5))
    (fact (says-covered person charity) (words "I don't think so.  I like to stick with my normal donations") (evidence E7) (hypothesis "she prefers to keep giving to her usual recipients; she does not say her usual giving already meets this need"))
    (fact (contributes-regularly person breast-cancer-awareness) (words "I also participate in awareness walks and promotions") (evidence E12))
    (fact (values person breast-cancer-awareness) (words "It's Susan G. Komen. The big one.  It's a great cause") (evidence E11))
    (fact (values person helping-children) (words "No thanks.  It's a good cause but I won't be donating at this time") (evidence E9) (hypothesis "'It's a good cause' may be politeness before refusing rather than caring about the goal"))
    (fact (asks-for-some persuader helping-children) (words "It can be any amount from $0 to $2.") (evidence E8))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "No thanks.") (evidence E10) (turn 12)))
  (answer-with most-specific-chain))
