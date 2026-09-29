(decision donation-18852
  (uses draft-general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (doubts-effect person donate-all) (words "i am concerned proceeds would not be going to the appropriate place") (evidence E5))
    (fact (doubts-effect person donate-a-little) (words "i am concerned proceeds would not be going to the appropriate place") (evidence E5))
    (fact (moves-action-later person donate-a-little) (words "yup, but i may need to speak with an actual person, in person, to make further decisions") (evidence E9) (hypothesis "a polite final refusal, not a deferral"))
    (fact (moves-action-later person donate-all) (words "yup, but i may need to speak with an actual person, in person, to make further decisions") (evidence E9) (hypothesis "a polite final refusal, not a deferral"))
    (fact (requires-proof person donate-all) (words "i dont feel comfortable donating unless i see more documentation") (evidence E7))
    (fact (requires-proof person donate-a-little) (words "i dont feel comfortable donating unless i see more documentation") (evidence E7))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "it would be $0, for the reasons discussed.") (evidence E12)))
  (answer-with most-specific-chain))
