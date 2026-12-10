(decision donation-6323
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (has-given-to person charity) (words "Yes, a couple times out of the year.") (evidence E2) (hypothesis "giving 'a couple times out of the year' as a regular habit: (contributes-regularly person charity)"))
    (fact (contributes-regularly person animal-welfare) (words "Yes, I've seen commercials. I normally donate to the SPCA") (evidence E3))
    (fact (values person helping-children) (words "I totally agree and  I would love too!") (evidence E5))
    (fact (approves person save-the-children) (words "That it something I would like to be apart of!") (evidence E11))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "I totally agree and  I would love too!") (evidence E5) (turn 10))
    (target donate-a-little (words "I would be willing to give $1") (evidence E7) (turn 12)))
  (answer-with most-specific-chain))
