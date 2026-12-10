(decision donation-7559
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (contributes-regularly person charity) (words "I frequently support people in their efforts to raise money for charities.") (evidence E2))
    (fact (asks-for persuader donate-all) (words "We are asking any supporters to donate $1 or $2 towards the Save the Children fund.") (evidence E5))
    (fact (asks-for persuader donate-a-little) (words "We are asking any supporters to donate $1 or $2 towards the Save the Children fund.") (evidence E5))
    (fact (asks-about person donation-prompt) (words "When should the request pop up?") (evidence E13))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-all (words "Sure, I'll donate $2") (evidence E12) (turn 14)))
  (answer-with most-specific-chain))
