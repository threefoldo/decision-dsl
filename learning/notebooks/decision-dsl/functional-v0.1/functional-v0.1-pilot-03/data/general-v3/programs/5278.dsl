(decision donation-5278
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person spreading-the-gospel) (words "I like to support organizations that are Christian based and help further the spread of the Gospel to all of God's children. Is this organization Christian or religious based?") (evidence E4))
    (fact (believes-effective person donate-all) (words "I think that is a very good charity that appears to be doing good work.") (evidence E3) (hypothesis "they judge the charity's work good, which may not be a belief that their own gift achieves anything"))
    (fact (believes-effective person donate-a-little) (words "I think that is a very good charity that appears to be doing good work.") (evidence E3) (hypothesis "they judge the charity's work good, which may not be a belief that their own gift achieves anything"))
    (fact (asks-for-some persuader helping-children) (words "Please donate your fee to this important charity or at least part of it.") (evidence E8) (hypothesis "the request names the whole fee first, which would be (asks-for persuader donate-all); the last request answered (turn 15, 'What amount') names no amount"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
