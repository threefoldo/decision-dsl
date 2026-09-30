(decision donation-18083
  (uses pfg-donation-v4)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-about person task-rules) (words "Does your task say something about donations?") (evidence E6) (turn 12))
    (fact (asks-about person persuader-amount) (words "What are you thinking about donating?") (evidence E10) (turn 16))
    (fact (same-situation persuader person) (words "Yes, I can see something which relates to save the children donation.") (evidence E7) (turn 13) (hypothesis "the persuader only plays a fellow worker; the person may not take them as one (the words never question it)"))
    (fact (takes persuader donate-a-little) (words "That's great<,I would also donate around $1 to $2") (evidence E14) (turn 19))
    (fact (doubts-effect person donate-all) (words "I don't know if it would actually go to a foundation") (evidence E11) (turn 16))
    (fact (doubts-effect person donate-a-little) (words "I don't know if it would actually go to a foundation") (evidence E11) (turn 16)))
  (targets
    (target donate-a-little (words "I'd be willing to donate $1") (evidence E13) (turn 18))
    (target donate-a-little (words "Okay, lets each donate $1") (evidence E15) (turn 20)))
  (statements
)
  (answer-with most-specific-chain))
