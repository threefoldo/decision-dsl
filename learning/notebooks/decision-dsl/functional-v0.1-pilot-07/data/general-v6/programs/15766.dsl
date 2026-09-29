(decision donation-15766
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for-some persuader helping-children-abroad) (words "Your donation will be directly deducted from your task payment. You can choose any amount from $0 to all your payment ($2).") (evidence E2))
    (fact (asks-about person overhead) (words "Have you checked out how much of each $ goes directly to the children? Like how much does admin cost?") (evidence E5))
    (fact (has-given-to person charity) (words "I donated every month for years to United Way, until the admin was arrested for embezzling!!!") (evidence E9))
    (fact (has-given-to person local-charities) (words "I also like to donate to local charities; Loaves and Fishes, Good Will, and Salvation Army.") (evidence E11))
    (fact (approves person international-scope) (words "Agreed. Well I would like to donate 1.00.") (evidence E13))
    (fact (believes-effective person donate-a-little) (words "I am pleased to see that it will help.") (evidence E16))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "Agreed. Well I would like to donate 1.00.") (evidence E13) (turn 12))
    (target donate-a-little (words "I would like to donate $1.00 to Save the Children.") (evidence E14) (turn 14)))
  (answer-with most-specific-chain))
