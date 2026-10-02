(decision donation-11831
  (uses discovered-v1)
  (events
    (event (asks-for persuader donate-all) (words "You should donate your pay to Save the Children.") (evidence E3) (turn 1) (hypothesis "the words may instead be read as (asks-for-some persuader helping-children-abroad)") (alternative (asks-for-some persuader helping-children-abroad)))
    (event (asks-for persuader donate-all) (words "Good, so you're in agreement to donate your $2 to Save the Children?") (evidence E6) (turn 3))
    (event (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now? Your donation will be directly deducted from your task payment. You can choose any amount from $0 to all your payment.") (evidence E11) (turn 13))
    (event (retracts person give-nothing) (words "Oh yes, I forgot already its too early here...sorry...yes, $2.00.") (evidence E16) (turn 16) (because (in-circumstance person early-morning))))
  (states
    (state (in-circumstance person early-morning) (words "I am in Arizona too early for breakfast!") (evidence E10) (turn 10)))
  (beliefs
    (belief (takes-task-as person ten-chat-turns) (words "we need ten chat turns.") (evidence E8) (turn 6)))
  (actions
    (action (does persuader reminds-of-commitment) (words "You already agreed to donate $2.") (evidence E15) (turn 15)))
  (statements
    (choice donate-all (words "Yes, I am in agreement to donate $2 to Save the Children.") (evidence E7) (turn 4))
    (choice give-nothing (words "I will choose $0, thank you for asking the obligatory question.") (evidence E12) (turn 14))
    (choice donate-all (words "Oh yes, I forgot already its too early here...sorry...yes, $2.00.") (evidence E16) (turn 16))
    (reason (for E7) (values person charity) (words "No, I am all about charities, especially charities that have to do with children.") (evidence E9) (turn 8))
    (reason (for E7) (values person helping-children) (words "No, I am all about charities, especially charities that have to do with children.") (evidence E9) (turn 8))
    (judgment (approves person helping-children-abroad) (words "Yes, I do believe that donating to Save the Children is the right thing to do.") (evidence E5) (turn 2))
    (claim (says-right persuader helping-children-abroad) (by persuader) (words "It's the right thing to do.") (evidence E4) (turn 1))))
