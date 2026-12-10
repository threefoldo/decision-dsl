(decision donation-6687
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-about person charity-activities) (words "depends...what do they do?") (evidence E3))
    (fact (asks-about person children-helped) (words "cool, do they help all types of children?") (evidence E5))
    (fact (asks-about person use-of-money) (words "oh...what is the money going to be used for?") (evidence E8))
    (fact (asks-about person charity-management) (words "is save the children well run you think?") (evidence E10))
    (fact (asks-about person persuader-gift) (words "how much do you think you can donate?") (evidence E11))
    (fact (offers-to-match persuader) (words "I can match your amount") (evidence E12))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "thnks and will do the same") (evidence E13) (turn 22)))
  (answer-with most-specific-chain))
