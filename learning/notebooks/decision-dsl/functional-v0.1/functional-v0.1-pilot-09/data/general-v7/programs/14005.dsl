(decision donation-14005
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (needed-for task-pay essentials) (words "I would if I didn't need it.") (evidence E5) (hypothesis "'I would if I didn't need it' may mean the person has none of the payment to spare: (none-to-spare person task-pay)"))
    (fact (means-limited person money) (words "I'm at my lowest point in life now.") (evidence E6))
    (fact (contributes-regularly person charity) (words "Beleive me I would if I didn't need it and like I've done my past 10 years.") (evidence E7) (hypothesis "the ten years of giving may have been to Save the Children itself or of another kind; the words name no goal"))
    (fact (asks-for-some persuader helping-children-abroad) (words "Would you be willing to donate some of the money?") (evidence E8) (hypothesis "'some of the money' may be read as a small part: (asks-for persuader donate-a-little)"))
    (fact (leaves-undecided person) (words "I may chose to do so or maybe not cus of my stance.") (evidence E11))
    (fact (asks-about person persuader-choice) (words "Are you going to donate?") (evidence E12))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
