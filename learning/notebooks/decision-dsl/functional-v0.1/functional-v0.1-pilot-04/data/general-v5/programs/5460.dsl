(decision donation-5460
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (doubts-effect person donate-all) (words "Do the donations actually help the organization?") (evidence E2))
    (fact (doubts-effect person donate-a-little) (words "Do the donations actually help the organization?") (evidence E2))
    (fact (asks-about person success-rate) (words "Ok if that were true what is their succession rate of getting through to the children or progression rate.") (evidence E7))
    (fact (asks-about person charity-history) (words "How long has the organization been established and what is the success rate of the program?") (evidence E3))
    (fact (rejects person program-services-figure) (words "Thats program services not to the kids themselves.") (evidence E9))
    (fact (interested-in person charity) (words "As far as donating I have no problem donating to a greater cause as long as it benefits others short term and long term.") (evidence E14) (hypothesis "the sentence may be about giving to causes in general, not about this ask"))
    (fact (moves-action-later person donate-all) (words "until I do further research") (evidence E18))
    (fact (moves-action-later person donate-a-little) (words "until I do further research") (evidence E18))
    (fact (rejects person coffee-cost-framing) (words "I don't purchase coffee") (evidence E15) (hypothesis "'I don't purchase coffee' may be only a factual aside, not a rejection of the small-amount argument"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "No i will not until I do further research.") (evidence E17) (turn 20)))
  (answer-with most-specific-chain))
