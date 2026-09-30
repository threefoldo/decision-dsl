(decision donation-18083
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (doubts-effect person donate-all) (words "I don't know if it would actually go to a foundation") (evidence E8) (turn 16))
    (fact (doubts-effect person donate-a-little) (words "I don't know if it would actually go to a foundation") (evidence E8) (turn 16) (hypothesis "'I don't know if it would actually go to a foundation' may be passing uncertainty that the persuadee set aside when agreeing to $1, rather than a doubt still held at the end"))
    (fact (asks-about person peer-amount) (words "What are you thinking about donating?") (evidence E7) (turn 16))
    (fact (same-situation persuader person) (words "I would also donate around $1 to $2") (evidence E11) (turn 19))
    (fact (takes persuader donate-a-little) (words "I would also donate around $1 to $2") (evidence E11) (turn 19)))
  (targets
    (target donate-a-little (words "Okay, lets each donate $1") (evidence E12) (turn 20)))
  (statements
)
  (answer-with most-specific-chain))
