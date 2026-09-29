(decision donation-17160
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (approves person save-the-children) (words "Yes I have, seems like a good org") (evidence E3))
    (fact (has-given-to person helping-children) (words "Yes, years ago I remember a presentation and we did donate then.") (evidence E11))
    (fact (contributes-regularly person animal-rescue) (words "I have since been donating to local animal rescue groups.  They really need the help.") (evidence E12) (hypothesis "the ongoing animal-rescue giving competes for what the person gives, so part of their giving is committed elsewhere"))
    (fact (asks-for persuader donate-a-little) (words "Would you be interested in giving a small donation??") (evidence E13))
    (fact (considers person donate-a-little) (words "I would definitely consider it.") (evidence E14))
    (fact (asks-about person amount) (words "How much do you think I should donate to Save the Children?") (evidence E15))
    (fact (gave-example persuader charity) (words "I personally do a little when I really need the money. Anywhere from a dime to a quarter. When I read something devastating, earned a good amount at work or feel better financially, it is more.") (evidence E16))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "I will donate $1.00") (evidence E17) (turn 20)))
  (answer-with most-specific-chain))
