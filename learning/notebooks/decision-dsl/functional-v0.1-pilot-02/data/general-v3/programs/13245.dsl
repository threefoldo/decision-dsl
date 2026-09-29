(decision donation-13245
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "I would like to as well, but feel now is not the best time for me financially.") (evidence E4) (hypothesis "she approves of this charity rather than stating helping children as her goal"))
    (fact (none-to-spare person task-pay) (words "I would like to as well, but feel now is not the best time for me financially.") (evidence E4) (hypothesis "she has some money free but chooses not to give now (keeps)"))
    (fact (small-is-enough person helping-children) (words "I agree with that mentality though, we can accomplish much with little. I hope to play my part in the future in this.") (evidence E10))
    (fact (moves-action-later person donate-all) (words "I will keep Save the Children foundation in mind once I start doing better in my financial management skills.") (evidence E5))
    (fact (moves-action-later person donate-a-little) (words "I will keep Save the Children foundation in mind once I start doing better in my financial management skills.") (evidence E5))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "I would have to give $0 right now.") (evidence E8) (turn 12)))
  (answer-with most-specific-chain))
