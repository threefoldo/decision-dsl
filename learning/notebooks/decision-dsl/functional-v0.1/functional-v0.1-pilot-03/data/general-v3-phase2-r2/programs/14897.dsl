(decision donation-14897
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (believes-effective person donate-all) (words "Sounds like a good charity") (evidence E7) (hypothesis "'Sounds like a good charity' may be approval of the charity, not a belief that the gift achieves its goal"))
    (fact (believes-effective person donate-a-little) (words "Sounds like a good charity") (evidence E7) (hypothesis "'Sounds like a good charity' may be approval of the charity, not a belief that the gift achieves its goal"))
    (fact (asks-for persuader donate-all) (words "do you think you could spare $2 today to help them continue their mission?") (evidence E8))
    (fact (believes-effective person donate-all) (words "through a website I trust.") (evidence E11) (hypothesis "trust in the website may be about the payment reaching the charity only, not about the gift achieving its goal"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-all (words "Yes I can") (evidence E9) (turn 14)))
  (answer-with most-specific-chain))
