(decision donation-17738
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for-some persuader charity) (words "It's been nice talking to you. I guess I should get to the point of the chat. Would you like to donate any of your earnings to Save The Children?") (evidence E4))
    (fact (believes-effective person donate-all) (words "Sure they are a reputable charity") (evidence E5) (hypothesis "reputation of the charity, not a belief about what this gift achieves"))
    (fact (believes-effective person donate-a-little) (words "Sure they are a reputable charity") (evidence E5) (hypothesis "reputation of the charity, not a belief about what this gift achieves"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I would be willing to donate 0.75 of mine no question.") (evidence E7) (turn 24)))
  (answer-with most-specific-chain))
