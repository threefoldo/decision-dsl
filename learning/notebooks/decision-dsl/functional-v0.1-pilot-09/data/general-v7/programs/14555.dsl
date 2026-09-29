(decision donation-14555
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-about person charity-work) (words "I haven't, what does that charity do?") (evidence E3))
    (fact (approves person helping-children-abroad) (words "Oh that sounds like a great cause!") (evidence E5))
    (fact (gave-example persuader helping-children-abroad) (words "Yes I have! I usually donate to them whenever I have extra money.") (evidence E7))
    (fact (asks-about person charity-website) (words "Do they have a website I could visit?") (evidence E8))
    (fact (considers person donate-a-little) (words "I may consider donating a small amount then") (evidence E9))
    (fact (interested-in person wildlife-conservation) (words "I haven't donated to them before, but I'm interested in helping the World Wildlife Fund") (evidence E13))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "You can put me down for a dollar") (evidence E11) (turn 12)))
  (answer-with most-specific-chain))
