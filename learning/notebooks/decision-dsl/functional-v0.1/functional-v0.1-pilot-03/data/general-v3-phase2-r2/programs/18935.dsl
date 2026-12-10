(decision donation-18935
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (contributes-regularly person charity) (words "I donate to breast cancer awareness, red cross and some locale charities") (evidence E5) (hypothesis "she may give to these charities occasionally rather than regularly; 'normal donations' (E7) suggests regular"))
    (fact (says-covered person charity) (words "I don't think so.  I like to stick with my normal donations") (evidence E7) (hypothesis "she may mean she prefers to give only within her own set of charities, not that her giving already covers this need"))
    (fact (values person breast-cancer-cause) (words "It's Susan G. Komen. The big one.  It's a great cause") (evidence E11))
    (fact (values person helping-children) (words "No thanks.  It's a good cause but I won't be donating at this time") (evidence E9) (hypothesis "calling it 'a good cause' may be politeness before a refusal rather than valuing the goal"))
    (fact (asks-for-some persuader charity) (words "It can be any amount from $0 to $2.") (evidence E8))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "I don't think so.  I like to stick with my normal donations") (evidence E7) (turn 10))
    (target give-nothing (words "No thanks.  It's a good cause but I won't be donating at this time") (evidence E9) (turn 12)))
  (answer-with most-specific-chain))
