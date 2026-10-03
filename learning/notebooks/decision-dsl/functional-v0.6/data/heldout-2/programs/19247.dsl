(decision donation-19247
  (uses discovered-v1)
  (events
    (event (asks-about person recipient-purpose) (words "Please do.") (evidence E3) (turn 6))
    (event (asks-about person persuader-trip) (words "What will you do when you get there?") (evidence E5) (turn 10))
    (event (asks-for-some persuader helping-children-abroad) (words "And you can help, too!") (evidence E15) (turn 13))
    (event (asks-about person means-of-giving) (words "How could I do that?") (evidence E7) (turn 14))
    (event (asks-for-some persuader helping-children-abroad) (words "If you'd be willing, you could donate some or all of your incoming payment for this task to STC!") (evidence E2) (turn 17))
    (event (claims-effective persuader donate-a-little) (words "There is no such thing as a small donation.") (evidence E16) (turn 17))
    (event (calls-small persuader task-pay) (words "It'd be nothing more than a bag of chips at the store.") (evidence E17) (turn 17) (hypothesis "the words may instead be read as (calls-small persuader small-part)") (alternative (calls-small persuader small-part)))
    (event (answers persuader person amount-acceptable) (words "That would be amazing!") (evidence E18) (turn 19)))
  (states
    (state (worries-too-little person donate-a-little) (words "Will that be ok?") (evidence E10) (turn 18) (hypothesis "asks only whether the amount is accepted by the task, not worried it is too little"))
    (state (feels-good-about person donate-a-little) (words "Wonderful.") (evidence E11) (turn 20)))
  (beliefs
    (belief (knows-need person helping-children-abroad) (words "I bet they can use the help.") (evidence E6) (turn 12) (hypothesis "a guess ('I bet') that the villages need help, not knowledge of the need")))
  (preferences
    (preference (interested-in person helping-children-abroad) (words "I would like that.") (evidence E8) (turn 16))
    (preference (considers person donate-a-little) (words "How about .50.") (evidence E9) (turn 18)))
  (relations
    (relation (related-to person children parent-of) (words "I do. 2 of them.") (evidence E13) (turn 2))))
