(decision donation-19695
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (none-to-spare person money) (words "Sounds like a good mission, but I probably won't be able to donate") (evidence E9) (hypothesis "'I probably won't be able to donate' may be a polite way of not wanting to, with no lack of money stated: (keeps person money)"))
    (fact (asks-for persuader donate-a-little) (words "I hate to push but is there any chance you could give just $0.25?") (evidence E15))
    (fact (keeps person money) (words "No thanks. I like to keep my money for now.") (evidence E16))
    (fact (approves person charity-mission) (words "Sounds like a good mission, but I probably won't be able to donate") (evidence E9))
    (fact (asks-about person how-to-donate) (words "Okay sounds interesting. How do people donate to the charity?") (evidence E7))
    (fact (has-given-to person charity) (words "Yes I have in the past, but not recently") (evidence E8))
    (fact (seldom-gives person charity) (words "Yes I have in the past, but not recently") (evidence E8))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target give-nothing (words "I would like to donate $0") (evidence E14) (turn 18)))
  (answer-with most-specific-chain))
