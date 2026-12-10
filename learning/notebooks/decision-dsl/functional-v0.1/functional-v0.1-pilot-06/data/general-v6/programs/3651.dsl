(decision donation-3651
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (approves person save-the-children) (words "Sounds really great.") (evidence E5))
    (fact (moved-by-need person helping-children) (words "That sounds scary and I'm glad there is an organization like this.") (evidence E9))
    (fact (asks-about person money-reaching-children) (words "Are we certain the money makes it to the children?") (evidence E10))
    (fact (approves person giving-from-task-pay) (words "That sounds convenient!") (evidence E13))
    (fact (small-is-enough persuader helping-children) (words "The smallest amount in donations does the greatest deed for humanity.") (evidence E12))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "I think I would like to donate.") (evidence E14) (turn 12))
    (target donate-a-little (words "I'd like to donate 0.15") (evidence E16) (turn 14)))
  (answer-with most-specific-chain))
