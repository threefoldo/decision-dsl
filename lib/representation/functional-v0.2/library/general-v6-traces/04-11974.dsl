(decision donation-11974
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (interested-in person helping-children-abroad) (words "I could help a bit") (evidence E6) (hypothesis "'I could help a bit' is a committed choice to give a small amount (target donate-a-little), later replaced by $2"))
    (fact (asks-about person typical-donation) (words "What is the typical donation?") (evidence E11))
    (fact (considers person donate-all) (words "I can definitely afford $2.") (evidence E13) (hypothesis "'I can definitely afford $2' commits to giving the whole $2 (target donate-all) rather than only saying it is affordable"))
    (fact (approves person sponsored-child-contact) (words "That would be great.") (evidence E10))
    (fact (asks-about person sponsored-child-information) (words "How will i recieve information regarding the sponsored child?") (evidence E15))
    (fact (approves person humanitarian-awards) (words "Wow, that is a great accomplishment") (evidence E8))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "I am happy to help.") (evidence E18) (turn 20)))
  (answer-with most-specific-chain))
