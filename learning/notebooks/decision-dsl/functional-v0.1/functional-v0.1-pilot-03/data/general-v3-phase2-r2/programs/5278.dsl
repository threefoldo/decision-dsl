(decision donation-5278
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person spreading-the-gospel) (words "I like to support organizations that are Christian based and help further the spread of the Gospel to all of God's children. Is this organization Christian or religious based?") (evidence E4) (hypothesis "a general statement of which organisations the person likes to support, not a goal that bears on this choice"))
    (fact (believes-effective person donate-all) (words "I think that is a very good charity that appears to be doing good work.") (evidence E3) (hypothesis "an appraisal of the charity's work in general ('appears to be'), not a belief that this gift would achieve its purpose"))
    (fact (believes-effective person donate-a-little) (words "I think that is a very good charity that appears to be doing good work.") (evidence E3) (hypothesis "an appraisal of the charity's work in general ('appears to be'), not a belief that this gift would achieve its purpose"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
