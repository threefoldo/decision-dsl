(decision donation-19016
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (believes-effective person donate-a-little) (words "Yes I agree it is doing gods work and makes a difference to make even a small donation to them.") (evidence E6))
    (fact (small-is-enough person helping-children) (words "but I think 0.30 cents is adequate to help out some of the children.") (evidence E17))
    (fact (believes-effective person donate-a-little) (words "i heard that they are very legitimate.") (evidence E12) (hypothesis "'very legitimate' is about the charity being honest and the money reaching it, not about whether her gift achieves its goal"))
    (fact (values person helping-children) (words "ok. that sounds legitimate to me. I want to help children and make my money go to good use.") (evidence E19))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I was thinking about making a donation of about 30 cents to the organization.") (evidence E4) (turn 4))
    (target donate-a-little (words "I am definitely making a donation to help them of 0.30 cents.") (evidence E13) (turn 12)))
  (answer-with most-specific-chain))
