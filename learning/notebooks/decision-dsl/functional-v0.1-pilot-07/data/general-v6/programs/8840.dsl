(decision donation-8840
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "I think helping children is very important") (evidence E4))
    (fact (moved-by-need person helping-children) (words "It breaks my heart too. I can't watch or look at those images.") (evidence E6))
    (fact (asks-for-some persuader charity) (words "Would you be willing to donate $1 or more from this HIT?") (evidence E14) (hypothesis "'$1 or more' may be read as a request for a named option, $1 being the small part: (asks-for persuader donate-a-little)"))
    (fact (interested-in person charity) (words "That would be great if we could do that here.") (evidence E12))
    (fact (gave-example persuader helping-children) (words "I'll donate $1, too.") (evidence E17))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "I could donate $1 today") (evidence E15) (turn 16)))
  (answer-with most-specific-chain))
