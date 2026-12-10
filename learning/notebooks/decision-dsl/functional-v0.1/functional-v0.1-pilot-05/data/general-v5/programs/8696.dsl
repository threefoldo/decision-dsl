(decision donation-8696
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (considers person donate-all) (words "Were you thinking of donating our payment to them as per the task description?") (evidence E4) (hypothesis "'donating our payment' may mean some of it, not all"))
    (fact (approves person helping-children-abroad) (words "Yeah certainly seems like it from what I've heard.") (evidence E3))
    (fact (asks-for-some persuader charity) (words "You can choose any amount from $0 to all your payment ($2).") (evidence E8))
    (fact (same-situation persuader person) (words "Were you thinking of donating our payment to them as per the task description?") (evidence E4))
    (fact (takes persuader donate-all) (words "Yes I feel every little bit can make a difference.") (evidence E5) (hypothesis "the persuader's 'Yes' agrees to donating without naming an amount, and 'every little bit' may mean a small part"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "Sounds good to me!") (evidence E6) (turn 8))
    (target donate-all (words "I'm good with the whole $2 if you are...") (evidence E9) (turn 10)))
  (answer-with most-specific-chain))
