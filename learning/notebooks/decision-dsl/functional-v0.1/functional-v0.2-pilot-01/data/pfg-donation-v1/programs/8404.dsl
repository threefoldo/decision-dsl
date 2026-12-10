(decision donation-8404
  (uses pfg-donation-v1)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (contributes-regularly person charity) (words "I try to donate when I can.  At least a couple of times  a  year.") (evidence E2))
    (fact (has-given-to person helping-children) (words "I have donated to both types.") (evidence E5))
    (fact (values person helping-children) (words "I have children though so I think children's cause are important.") (evidence E6))
    (fact (means-limited person money) (words "I try to donate when I can.  At least a couple of times  a  year.") (evidence E2) (hypothesis "'when I can' may refer to occasions rather than means; the $1 may simply be a habitual share, with the whole pay free.")))
  (targets
    (target donate-a-little (words "Yes, I would like to donate $1.") (evidence E18) (turn 20)))
  (statements
    (approval (approves person helping-children-abroad) (words "it sounds like they do good and important work!") (evidence E11)))
  (answer-with most-specific-chain))
