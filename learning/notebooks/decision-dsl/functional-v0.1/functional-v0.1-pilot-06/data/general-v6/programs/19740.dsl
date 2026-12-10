(decision donation-19740
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "yes i like") (evidence E7) (hypothesis "'yes i like' only echoes the question and states no preference, so no values fact"))
    (fact (has-given-to person helping-children) (words "yes i donate") (evidence E9) (hypothesis "'yes i donate' is a committed declaration to donate in this task: a target 'donate' instead of this fact"))
    (fact (leaves-undecided person) (words "ok tell about your family") (evidence E11))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
