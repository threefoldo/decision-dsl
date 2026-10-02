(decision donation-8448
  (uses discovered-v1)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "Would you consider donating to this cause?") (evidence E2) (turn 1))
    (event (asks-about person helping-children-abroad) (words "can you tell me more about it?") (evidence E4) (turn 2))
    (event (answers persuader person helping-children-abroad) (words "They work with children in less fortunate countries and war torn areas.") (evidence E5) (turn 3))
    (event (states-payment persuader 2) (words "You can choose any amount from 0$ to 2$, whatever you do choose to donate will be going to help unfortunate children.") (evidence E3) (turn 5))
    (event (claims-effective persuader helping-children-abroad) (words "You can choose any amount from 0$ to 2$, whatever you do choose to donate will be going to help unfortunate children.") (evidence E3) (turn 5)))
  (states
    (state (hopes-effective person donate-a-little) (words "I hope this helps.") (evidence E9) (turn 6))
    (state (feels-good-about person helping-children-abroad) (words "I cant wait to hear the progress this charity makes.") (evidence E11) (turn 8))
    (state (feels-good-about person donate-a-little) (words "I dont regret making this donation!") (evidence E13) (turn 12)))
  (beliefs
    (belief (expects-others-give person helping-children-abroad) (words "I think more people will donate to this great cause too!") (evidence E15) (turn 14)))
  (preferences
    (preference (interested-in person helping-children-abroad) (words "I think I would love to help the children") (evidence E7) (turn 4))
    (preference (values person charity) (words "I love to help!") (evidence E16) (turn 18)))
  (actions
    (action (does person looks-up) (words "I will check it out right now!") (evidence E12) (turn 10)))
  (statements
    (choice donate-a-little (words "I think I will go with 1.50.") (evidence E8) (turn 6))
    (judgment (approves person helping-children-abroad) (words "Oh wow that seems great.") (evidence E6) (turn 4))
    (judgment (approves person helping-children-abroad) (words "The site looks great!") (evidence E14) (turn 12))))
