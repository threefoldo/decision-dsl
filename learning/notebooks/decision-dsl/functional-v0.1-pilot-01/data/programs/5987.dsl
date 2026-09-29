(decision donation-5987
  (uses general-v1)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (moves-action-later person donate-all) (words "I do hope that I become more educated about it so that I can donate in the future.") (evidence E14))
    (fact (moves-action-later person donate-a-little) (words "I do hope that I become more educated about it so that I can donate in the future.") (evidence E14))
    (fact (values person helping-children) (words "Vaccinations are important for children as well as education.") (evidence E11))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "I just can't donate to something I can't research online.") (evidence E13)))
  (answer-with most-specific-chain))
