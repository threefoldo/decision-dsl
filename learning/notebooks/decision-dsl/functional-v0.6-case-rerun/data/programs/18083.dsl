(decision donation-18083
  (uses pfg-donation-v5)
  (events
    (event (life-event person new-job) (words "I just started the other day so I'm not sure yet.") (evidence E5) (turn 10))
    (event (asks-about person task-options) (words "Does your task say something about donations?") (evidence E6) (turn 12))
    (event (asks-about person persuader-gift) (words "What are you thinking about donating?") (evidence E10) (turn 16))
    (event (takes persuader donate-a-little) (words "That's great<,I would also donate around $1 to $2") (evidence E14) (turn 19)))
  (states
    (state (same-situation persuader person) (words "It says here that I can donate the extra gain which I earn I can donate it to the children") (evidence E9) (turn 15) (hypothesis "the persuader is the one asking, not a fellow worker deciding the same thing")))
  (beliefs
    (belief (doubts-effect person donate-all) (words "I don't know if it would actually go to a foundation") (evidence E11) (turn 16))
    (belief (doubts-effect person donate-a-little) (words "I don't know if it would actually go to a foundation") (evidence E11) (turn 16)))
  (statements
    (choice donate-a-little (words "I'd be willing to donate $1") (evidence E13) (turn 18))
    (choice donate-a-little (words "Okay, lets each donate $1") (evidence E15) (turn 20))))
