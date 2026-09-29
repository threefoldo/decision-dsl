(decision donation-17262
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-about person helping-children-abroad) (words "what does Save the Children do?") (evidence E7))
    (fact (approves person helping-children-abroad) (words "That seems really cool.") (evidence E11))
    (fact (has-given-to person helping-children) (words "I donate to St Judes sometimes") (evidence E5) (hypothesis "St Judes counts only as a charity, a single exception that says nothing about giving to children's goals: (has-given-to person charity)"))
    (fact (gave-example persuader helping-children) (words "That's okay, But I like to donate children charity") (evidence E13))
    (fact (leaves-undecided person) (words "The persuader never asks the persuadee to donate or names an amount; the persuadee states no choice.") (evidence E16))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
