(decision donation-11156
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "this one sounds good because i want to help children") (evidence E8))
    (fact (has-given-to person charity) (words "i do like to donate to charities") (evidence E7) (hypothesis "'i do like to donate to charities' may state a liking only, not that she has given before"))
    (fact (believes-effective person donate-all) (words "okay, it looks great. I see they are top rated charity") (evidence E13) (hypothesis "'looks great ... top rated charity' may be approval of the charity's rating, not a belief that her gift achieves what it is for"))
    (fact (believes-effective person donate-a-little) (words "okay, it looks great. I see they are top rated charity") (evidence E13) (hypothesis "'looks great ... top rated charity' may be approval of the charity's rating, not a belief that her gift achieves what it is for"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
