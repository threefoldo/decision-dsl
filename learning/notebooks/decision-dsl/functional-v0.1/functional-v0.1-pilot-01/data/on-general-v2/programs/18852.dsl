(decision donation-18852
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (moves-action-later person donate-all) (words "yup, but i may need to speak with an actual person, in person, to make further decisions") (evidence E10) (hypothesis "the deferral may be a polite final refusal rather than a real move of the decision to later"))
    (fact (moves-action-later person donate-a-little) (words "yup, but i may need to speak with an actual person, in person, to make further decisions") (evidence E10) (hypothesis "the deferral may be a polite final refusal rather than a real move of the decision to later"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "for today, it would be $0, for the reasons discussed.") (evidence E13)))
  (answer-with most-specific-chain))
