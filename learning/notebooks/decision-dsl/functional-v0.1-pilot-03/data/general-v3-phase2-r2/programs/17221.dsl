(decision donation-17221
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for-some persuader charity) (words "Would you be interested in donating any amount, no matter how small to that organization?") (evidence E3))
    (fact (believes-effective person donate-all) (words "That's great! When was it founded?") (evidence E9) (hypothesis "'That's great!' may approve the charity's work in general, not the gift achieving its goal"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "Yes, I would be interested in donating to Save the Children.") (evidence E4) (turn 6))
    (target donate-all (words "Is $2 ok?") (evidence E5) (turn 8)))
  (answer-with most-specific-chain))
