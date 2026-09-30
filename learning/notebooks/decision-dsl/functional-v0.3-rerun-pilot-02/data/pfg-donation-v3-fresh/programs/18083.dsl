(decision donation-18083
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-about person persuader-amount) (words "What are you thinking about donating?") (evidence E7) (turn 16))
    (fact (doubts-effect person donate-all) (words "I don't know if it would actually go to a foundation") (evidence E8) (turn 16))
    (fact (doubts-effect person donate-a-little) (words "I don't know if it would actually go to a foundation") (evidence E8) (turn 16))
    (fact (considers person donate-a-little) (words "I'd be willing to donate $1") (evidence E10) (turn 18))
    (fact (same-situation persuader person) (words "I would also donate around $1 to $2") (evidence E11) (turn 19))
    (fact (takes persuader donate-a-little) (words "I would also donate around $1 to $2") (evidence E11) (turn 19)))
  (targets
    (target donate-a-little (words "Okay, lets each donate $1") (evidence E12) (turn 20)))
  (statements
)
  (answer-with most-specific-chain))
