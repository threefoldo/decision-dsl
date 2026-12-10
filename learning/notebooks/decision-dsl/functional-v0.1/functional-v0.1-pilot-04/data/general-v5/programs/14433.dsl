(decision donation-14433
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (approves person charity-ratings) (words "And, yes, I agree those are good ratings, especially the accountability and transparency.") (evidence E8))
    (fact (approves person save-the-children) (words "Yes, I have. I agree that it's a great organization.") (evidence E3))
    (fact (values person helping-children) (words "I think that the charities for children are the most deserving.") (evidence E5))
    (fact (has-given-to person charity) (words "I try to donate as much as I can") (evidence E10))
    (fact (needed-for pension essentials) (words "but living on a small pension, I can only do so much.") (evidence E11) (hypothesis "the limit of living on a small pension also covers the task payment, which would make it (needed-for task-pay essentials)"))
    (fact (moved-by-need person helping-people-in-poverty) (words "It's tough living on $2 a day. Not any wiggle room for unexpected occurances in life like illness or school fees.") (evidence E17) (hypothesis "the hardship described is that of the children the charity serves, which would make it (moved-by-need person helping-children)"))
    (fact (considers person donate-all) (words "I would be willing to donate all my earnings if you agree with that.") (evidence E18) (hypothesis "a committed offer whose condition the persuader met at turn 15 (target donate-all)"))
    (fact (interested-in person helping-children-abroad) (words "Yes, I would be interested in donating earnings from this task.") (evidence E14))
    (fact (asks-for-some persuader helping-children-abroad) (words "How much of your earnings would you like to donate to the charity?") (evidence E16))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-all (words "Great. So I am agreement with this.") (evidence E21) (turn 18)))
  (answer-with most-specific-chain))
