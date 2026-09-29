(decision donation-8820
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (needed-for task-pay essentials) (words "I am on the verge of being homeless and this is my only source of income.") (evidence E4) (hypothesis "'this is my only source of income' may mean online task work in general rather than this $2 payment"))
    (fact (values person helping-children) (words "That is awful.") (evidence E11) (hypothesis "'That is awful' is a reaction to the account, not a statement that the person cares about the goal"))
    (fact (spare-only person small-part) (words "I wish I could do more.") (evidence E17))
    (fact (asks-for persuader donate-a-little) (words "No pressure here but do you change your mind on donating?  Even if it is a small donation every penny will help these people in need") (evidence E15) (hypothesis "the ask may be open ('do you change your mind on donating?'), an asks-for-some for helping-children rather than a small amount"))
    (fact (takes persuader donate-all) (words "I was thinking about doing a dollar but now I am thinking I will give all of it.") (evidence E5))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "I do, but I also do not want to donate anything today.") (evidence E2) (turn 6))
    (target give-nothing (words "You can do that if you want, but I am keeping my full payment.") (evidence E7) (turn 10))
    (target donate-a-little (words "I will donate 25 cents.") (evidence E16) (turn 18)))
  (answer-with most-specific-chain))
