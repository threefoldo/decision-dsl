(decision donation-5278
  (uses general-v4)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person spreading-the-gospel) (words "I like to support organizations that are Christian based and help further the spread of the Gospel to all of God's children. Is this organization Christian or religious based?") (evidence E4))
    (fact (asks-about person total-revenue) (words "What is the total revenue?") (evidence E14))
    (fact (believes-effective person donate-all) (words "I think that is a very good charity that appears to be doing good work.") (evidence E3) (hypothesis "The words judge the charity's work in general, not that this gift would achieve its purpose."))
    (fact (believes-effective person donate-a-little) (words "I think that is a very good charity that appears to be doing good work.") (evidence E3) (hypothesis "The words judge the charity's work in general, not that this gift would achieve its purpose."))
    (fact (considers person donate-all) (words "Maybe. In which countries do they serve?") (evidence E7) (hypothesis "'Maybe' may answer giving in general, not the whole payment asked for at turn 9."))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
