(decision donation-9770
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (interested-in person helping-children-abroad) (words "I would want to do some research first but that would be a possibility.") (evidence E4) (hypothesis "'that would be a possibility' may be only politeness, not interest"))
    (fact (doubts-effect person donate-all) (words "I also want to make sure my donations are not going into the pockets of money hungry CEO's.") (evidence E7))
    (fact (doubts-effect person donate-a-little) (words "I also want to make sure my donations are not going into the pockets of money hungry CEO's.") (evidence E7))
    (fact (rejects person persuader-assurance) (words "How can you assure me? Do you work for them?") (evidence E9))
    (fact (rejects person ceo-pay-defence) (words "that is only salary. It doesnt include extras that all CEO's receive.") (evidence E11))
    (fact (none-to-spare person available-funds) (words "I just do not have the funds available.") (evidence E16) (hypothesis "a closing reason after the CEO dispute rather than the operative one; the words do not tie the funds to the task payment"))
    (fact (values person helping-children) (words "I am all for helping children in any way possible.") (evidence E3))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "I chose to donate $0.") (evidence E17) (turn 20)))
  (answer-with most-specific-chain))
