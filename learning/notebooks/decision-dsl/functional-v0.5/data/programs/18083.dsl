(decision donation-18083
  (uses pfg-donation-v4)
  (events
    (event (life-event person new-work) (words "I just started the other day so I'm not sure yet.") (evidence E5) (turn 10))
    (event (asks-about person task-donation-terms) (words "Does your task say something about donations?") (evidence E6) (turn 12))
    (event (asks-about person persuader-amount) (words "What are you thinking about donating?") (evidence E10) (turn 16)))
  (statements
    (choice (one-of donate-all donate-a-little) (by persuader) (words "I wish to donate because that is very small amount and I am happy that I can help them at least this way") (evidence E12) (turn 17))
    (choice donate-a-little (words "I'd be willing to donate $1") (evidence E13) (turn 18))
    (choice donate-a-little (by persuader) (words "That's great<,I would also donate around $1 to $2") (evidence E14) (turn 19))
    (choice donate-a-little (words "Okay, lets each donate $1") (evidence E15) (turn 20))
    (reason (for E12) (says "it is a very small amount and the persuader is happy to help this way") (words "I wish to donate because that is very small amount and I am happy that I can help them at least this way") (evidence E12) (turn 17))
    (judgment (doubts person helping-children-abroad) (words "I don't know if it would actually go to a foundation") (evidence E11) (turn 16))
    (claim (says "the persuader's task mentions a Save the Children donation") (by persuader) (words "Yes, I can see something which relates to save the children donation.") (evidence E7) (turn 13))
    (claim (says "the person's task says any amount from $0 to $2 can be chosen") (words "Mine just says that I can choose any amount from $0-2") (evidence E8) (turn 14))
    (claim (says "the persuader's task says the extra earnings can be donated to the children") (by persuader) (words "It says here that I can donate the extra gain which I earn I can donate it to the children") (evidence E9) (turn 15))))
