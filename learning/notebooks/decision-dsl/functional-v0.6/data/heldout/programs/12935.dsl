(decision donation-12935
  (uses discovered-v1)
  (events
    (event (asks-about person recipient) (words "What charity are you talking about?") (evidence E3) (turn 4))
    (event (asks-about person recipient) (words "Do you know how long they've been around?") (evidence E4) (turn 6))
    (event (asks-about person persuader-gift) (words "what are your contribution plans?") (evidence E5) (turn 8))
    (event (answers persuader person persuader-gift) (words "I am debating between 50% and all of the bonus.  So between 1 and 2 dollars.") (evidence E6) (turn 9))
    (event (asks-for persuader donate-a-little) (words "So that $1 will be deducted from the payment.") (evidence E12) (turn 13)))
  (preferences
    (preference (considers persuader donate-a-little) (words "I am debating between 50% and all of the bonus.  So between 1 and 2 dollars.") (evidence E6) (turn 9))
    (preference (considers persuader donate-all) (words "I am debating between 50% and all of the bonus.  So between 1 and 2 dollars.") (evidence E6) (turn 9))
    (preference (considers person donate-a-little) (words "I'm thinking about the same") (evidence E7) (turn 10) (hypothesis "'the same' takes the persuader's $1-$2 range; other reading: 'the same' means also undecided, no range taken"))
    (preference (considers person donate-all) (words "I'm thinking about the same") (evidence E7) (turn 10) (hypothesis "'the same' takes the persuader's $1-$2 range; other reading: 'the same' means also undecided, no range taken")))
  (statements
    (choice donate-a-little (words "I'd give a dollar to help.") (evidence E10) (turn 12))
    (reason (for E10) (aims-at person helping-children-abroad) (words "I'd give a dollar to help.") (evidence E10) (turn 12))
    (judgment (approves person helping-children-abroad) (words "I agree about the donation option.") (evidence E2) (turn 2))
    (judgment (approves person donate-a-little) (words "OK, they're making it easy to help") (evidence E13) (turn 14))
    (judgment (approves person donate-a-little) (words "yes, everyone wins") (evidence E14) (turn 16))
    (claim (believes-effective persuader donate-a-little) (by persuader) (words "From the description, they seem to have a pretty low overhead so even $1 will go directly toward the charitable efforts.") (evidence E8) (turn 11))
    (claim (cites-unit-cost persuader helping-children-abroad 0.90) (by persuader) (words "The water filters they use only cost $.90") (evidence E9) (turn 11))))
