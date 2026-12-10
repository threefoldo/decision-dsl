(decision donation-4385
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "I have recently gotten involved in a charity for children. This charity helps under priveledge kids.") (evidence E2) (hypothesis "the involvement may be the persuader script she believes she was given (she calls it 'a new experience'), not her own goal"))
    (fact (same-situation persuader person) (words "I will donate if you will. Are you also willing to give up part of your payment as well? If so, then you can count me in for $1.") (evidence E6))
    (fact (takes persuader donate-a-little) (words "I am also willing to give $1.") (evidence E9))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I will give a dollar.") (evidence E8)))
  (answer-with most-specific-chain))
