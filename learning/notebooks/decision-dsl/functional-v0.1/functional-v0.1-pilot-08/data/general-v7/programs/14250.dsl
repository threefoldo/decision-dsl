(decision donation-14250
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (approves person helping-children-abroad) (words "sounds good. i'm all for that.") (evidence E4) (hypothesis "(values person helping-children): 'i'm all for that' read as caring about the goal, not only approving it"))
    (fact (values person helping-children) (words "well the children are the future.") (evidence E5))
    (fact (small-is-enough person helping-children) (words "30 cents can buy a lot of food in other countries") (evidence E9) (hypothesis "the person takes the whole payment to be 30 cents, so the sentence states the worth of giving all of it, not that a small part is enough"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-all (words "all of it") (evidence E7) (turn 8)))
  (answer-with most-specific-chain))
