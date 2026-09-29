(decision donation-6484
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (contributes-regularly person charity) (words "I donate to lots of other causes - my church, HIV issues and others.") (evidence E8))
    (fact (says-covered person charity) (words "I donate to lots of other causes - my church, HIV issues and others.") (evidence E8) (hypothesis "the other causes are named only as what they give to, not as covering this request"))
    (fact (values person helping-children) (words "Yes. I care about those things.") (evidence E4))
    (fact (has-given-to person helping-children) (words "I did 3 mission trips to Africa working with children orphaned by AIDS and placed in foster homes by a Christian organization.") (evidence E5))
    (fact (needed-for platform-earnings travel) (words "It's a small way to add a bit of extra money to the pot for travel.") (evidence E12) (hypothesis "the travel pot is small talk after the refusal, not a use that keeps the payment from being given"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target give-nothing (words "I think I'll pass.") (evidence E7) (turn 14)))
  (answer-with most-specific-chain))
