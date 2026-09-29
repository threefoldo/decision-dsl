(decision donation-10534
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-the-less-fortunate) (words "yes.we have an obligation to help the less fortunate") (evidence E5))
    (fact (names-amount person fifteen-dollars) (words "i could do $15.") (evidence E12) (hypothesis "read against the $2 payment, an amount above it may mean giving all of it, which would make this a target donate-all rather than a fact"))
    (fact (asks-for-some persuader charity) (words "What amount would you be willing to donate") (evidence E10))
    (fact (asks-about person others-gifts) (words "i shouldn't care but how does my donation compare to others? am i giving less or more do you know?") (evidence E14))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "yes.i think it is a worthwhile charity") (evidence E3) (turn 2)))
  (answer-with most-specific-chain))
