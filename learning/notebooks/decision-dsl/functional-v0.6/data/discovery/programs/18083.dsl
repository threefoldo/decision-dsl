(decision donation-18083
  (uses discovered-v1)
  (events
    (event (takes persuader donate-a-little) (words "That's great<,I would also donate around $1 to $2") (evidence E14) (turn 19)))
  (events
    (event (asks-about person task-instructions) (words "Does your task say something about donations?") (evidence E6) (turn 12))
    (event (answers persuader person task-instructions) (words "Yes, I can see something which relates to save the children donation.") (evidence E7) (turn 13))
    (event (asks-about person persuader-amount) (words "What are you thinking about donating?") (evidence E10) (turn 16)))
  (states
    (state (new-to person paid-online-work) (words "I just started the other day so I'm not sure yet.") (evidence E5) (turn 10))
    (state (same-situation persuader person) (words "It says here that I can donate the extra gain which I earn I can donate it to the children") (evidence E9) (turn 15) (hypothesis "the persuader may be presenting themselves as a fellow worker without being in the same task")))
  (relations
    (relation (related-to person paid-online-work works-at) (words "I had class this afternoon and just turking the rest of the day.") (evidence E4) (turn 4)))
  (statements
    (choice (one-of donate-all donate-a-little) (by persuader) (words "I wish to donate because that is very small amount and I am happy that I can help them at least this way") (evidence E12) (turn 17))
    (choice donate-a-little (words "I'd be willing to donate $1") (evidence E13) (turn 18))
    (choice donate-a-little (by persuader) (words "That's great<,I would also donate around $1 to $2") (evidence E14) (turn 19))
    (choice donate-a-little (words "Okay, lets each donate $1") (evidence E15) (turn 20))
    (judgment (doubts person helping-children-abroad) (words "I don't know if it would actually go to a foundation") (evidence E11) (turn 16))))
