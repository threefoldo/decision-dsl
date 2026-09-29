(decision donation-20630
  (uses draft-general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for-some persuader charity) (words "Hey, i need some donation") (evidence E2))
    (fact (takes persuader donate-a-little) (words "$1 for now") (evidence E15) (hypothesis "'$1 for now' may be the persuader's plan rather than what they take, and it may not bear on her amount at all (phase-1 hypothesis)"))
    (fact (gave-example persuader charity) (words "$1 for now") (evidence E15))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "I will donate.") (evidence E9) (turn 8))
    (target donate-a-little (words "I will donate .50") (evidence E18) (turn 20)))
  (answer-with most-specific-chain))
