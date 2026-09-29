(decision donation-6383
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (feels-duty person helping-children) (words "feel that people should do as much as they can if they are able to help anybody out.") (evidence E6))
    (fact (values person helping-children) (words "Children are the future of this world and unfortunately are the ones that end up hurt in the long run") (evidence E10))
    (fact (small-is-enough person helping-children) (words "just a few pennies can do so much.") (evidence E7))
    (fact (moved-by-need person helping-children) (words "It upsets me a great deal.") (evidence E9))
    (fact (has-given-to person charity) (words "donated to American Red Cross and some local charities.") (evidence E3))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "I would like to donate $0.50 to Save the Children.") (evidence E12) (turn 18)))
  (answer-with most-specific-chain))
