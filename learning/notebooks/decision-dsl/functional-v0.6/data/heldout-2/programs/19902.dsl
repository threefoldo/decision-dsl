(decision donation-19902
  (uses discovered-v1)
  (events
    (event (asks-about person persuader-knowledge) (words "Are you familiar with Save the Children?") (evidence E2) (turn 6))
    (event (asks-about person recipient-purpose) (words "Can you tell me something about them?") (evidence E4) (turn 8))
    (event (asks-about person persuader-giving) (words "Do you donate to those charities?") (evidence E5) (turn 10))
    (event (gave-example persuader charity) (words "Yes, But for the past one year I did not give any donation.") (evidence E17) (turn 11))
    (event (stopped-giving persuader charity) (words "Yes, But for the past one year I did not give any donation.") (evidence E17) (turn 11))
    (event (asks-about person persuader-giving) (words "How much do you donate on average?") (evidence E6) (turn 12))
    (event (gave-example persuader charity) (words "I donate averagely 50 Dollars.") (evidence E18) (turn 13))
    (event (describes person helping-children-abroad) (words "Well Save the Children is an international non-governmental organisation that promotes children's rights, provides relief and helps support children in developing countries.") (evidence E9) (turn 18))
    (event (names-amount person 5) (words "A $5 donation would be great I believe.") (evidence E10) (turn 18))
    (event (has-given-to person helping-children-abroad) (words "I donated $5 just right now.") (evidence E11) (turn 20) (hypothesis "the words may instead be read as (has-given-to person charity)") (alternative (has-given-to person charity)))
    (event (claims-amount person 5) (words "I donated $5 just right now.") (evidence E11) (turn 20)))
  (states
    (state (knows-little-about person helping-children-abroad) (words "I am not too familiar with that particular organization.") (evidence E3) (turn 8))
    (state (knows-little-about persuader helping-children-abroad) (words "Yes, But i don't know about organization.") (evidence E19) (turn 17)))
  (preferences
    (preference (interested-in person charity) (words "I would like to find a good organization to donate to toay.") (evidence E7) (turn 16)))
  (habits
    (habit (seldom-gives person charity) (words "I have not donated to any yet.") (evidence E15) (turn 12)))
  (actions
    (action (does person urges-other-to-give) (words "Would you do the same?") (evidence E8) (turn 16))
    (action (does person urges-other-to-give) (words "You should do the same!") (evidence E12) (turn 20)))
  (statements
    (claim (has-given-to person helping-children-abroad) (words "I donated $5 just right now.") (evidence E11) (turn 20))))
