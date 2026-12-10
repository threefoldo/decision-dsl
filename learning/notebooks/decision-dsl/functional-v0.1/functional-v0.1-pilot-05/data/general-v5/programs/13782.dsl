(decision donation-13782
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "I agree. We should protect vulnerable children.") (evidence E2))
    (fact (believes-effective person donate-a-little) (words "I'm happy to donate to a worthy organization.") (evidence E11) (hypothesis "'worthy organization' may be moral approval of the charity, not a belief that the gift achieves what it is for; it would then be (approves person the-charity)"))
    (fact (asks-about person the-minimum-and-maximum-amounts) (words "What are the minimum and maximum amounts?") (evidence E7))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I will donate 20 cents of my task payment to Save the Children.") (evidence E9) (turn 12)))
  (answer-with most-specific-chain))
