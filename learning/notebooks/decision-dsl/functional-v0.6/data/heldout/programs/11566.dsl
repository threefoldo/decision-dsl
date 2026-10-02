(decision donation-11566
  (uses discovered-v1)
  (events
    (event (asks-about person helping-children-abroad) (words "What sort of assistance do they offer specifically?") (evidence E5) (turn 4))
    (event (asks-about person persuader) (words "Are you at all associated with Save the Children?") (evidence E6) (turn 6))
    (event (asks-about person helping-children-abroad) (words "What's the best way to get involved in your opinion?") (evidence E7) (turn 8))
    (event (claims-effective persuader donate-a-little) (words "Even small donations have a huge impact.") (evidence E20) (turn 9))
    (event (asks-about person helping-children-abroad) (words "Do you know where I can go to donate?") (evidence E8) (turn 10))
    (event (asks-about person helping-children-abroad) (words "Do you know where Save the Children mainly operates out of?") (evidence E9) (turn 12))
    (event (asks-for-some persuader helping-children-abroad) (words "Would you like to donation a portion of your task payment today to get the ball rolling?") (evidence E2) (turn 17) (hypothesis "the words may instead be read as (asks-for persuader donate-a-little)") (alternative (asks-for persuader donate-a-little)))
    (event (asks-for-some persuader helping-children-abroad) (words "How much would you like to contribute?") (evidence E23) (turn 19)))
  (preferences
    (preference (pays-by person task-transfer) (words "That'd be fantastic!") (evidence E12) (turn 12))
    (preference (interested-in person helping-children-abroad) (words "I would definitely like to make a donation!") (evidence E14) (turn 18)))
  (statements
    (choice donate-all (words "I'll gladly give all of my payment.") (evidence E15) (turn 20))
    (judgment (approves person helping-children-abroad) (words "Wow, they really help people all around the world.") (evidence E11) (turn 6))))
