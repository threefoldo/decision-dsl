(decision donation-15455
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for persuader donate-a-little) (words "I believe so.  Would you be willing to donate 10 cents?") (evidence E7))
    (fact (considers person donate-a-little) (words "Maybe I'll give them 12 cents in your honor.") (evidence E12))
    (fact (asks-about person persuader-bonus) (words "Do you get an awesome bonus for convincing me to donate?") (evidence E11))
    (fact (asks-about person persuader-gift) (words "Did you donate?") (evidence E15))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "I think I could donate 10 cents.") (evidence E8) (turn 8)))
  (answer-with most-specific-chain))
