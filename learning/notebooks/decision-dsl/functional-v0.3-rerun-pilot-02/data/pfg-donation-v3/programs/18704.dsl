(decision donation-18704
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (committed-elsewhere person money) (words "since I just had a baby and trying to save money for my baby.") (evidence E6) (turn 8))
    (fact (asks-for persuader donate-a-little) (words "Are you sure even the little amount could help? And it will come right out of the pay you make from this task.") (evidence E9) (turn 11))
    (fact (has-given-to person helping-children-abroad) (words "I have that for monthly donation with them but I cancelled it at the moment") (evidence E5) (turn 8))
    (fact (values person helping-children) (words "Yes, kids really change your perspective of life. They are so innocent and we can all learn from them.") (evidence E14) (turn 20))
    (fact (offers-to-match persuader) (words "since you are willing to help I will match your donate with my pay also") (evidence E12) (turn 15)))
  (targets
    (target donate-a-little (words "okay lets do $1.") (evidence E10) (turn 12)))
  (statements
)
  (answer-with most-specific-chain))
