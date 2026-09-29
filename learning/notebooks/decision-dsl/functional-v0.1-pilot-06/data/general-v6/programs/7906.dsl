(decision donation-7906
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (committed-elsewhere person money) (words "any way I can eliminate an expense would go to paying off my debt.") (evidence E13) (hypothesis "'any way I can eliminate an expense would go to paying off my debt' may mean the person has nothing at all to spare (none-to-spare person money), not only that part is committed"))
    (fact (rejects person guilt-appeal) (words "Yes, with absolutely no guilt.") (evidence E12))
    (fact (asks-for-some persuader helping-children) (words "You could very easily donate ANY portion of the $2.00 you will potentially make doing this right now") (evidence E2))
    (fact (approves person save-the-children) (words "A worthy cause indeed.") (evidence E3))
    (fact (approves person spending-split) (words "Seems like a valid distribution.") (evidence E5))
    (fact (committed-elsewhere person money) (words "any way I can eliminate an expense would go to paying off my debt.") (evidence E13))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "Yes, I will donate $1.00.") (evidence E16) (turn 22)))
  (answer-with most-specific-chain))
