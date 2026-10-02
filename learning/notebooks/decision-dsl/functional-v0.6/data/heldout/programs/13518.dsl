(decision donation-13518
  (uses discovered-v1)
  (events
    (event (asks-for-some persuader charity) (words "would you like to donate to a charity") (evidence E2) (turn 1))
    (event (asks-about person persuader-gift) (words "which charity have you donated to?") (evidence E4) (turn 2))
    (event (asks-about person average-gift) (words "What is the average amount that people donate?") (evidence E6) (turn 6))
    (event (answers persuader person average-gift) (words "The average is $50.") (evidence E7) (turn 7))
    (event (asks-about person how-to-give) (words "Is ther a point of contact fore the donation?") (evidence E10) (turn 10))
    (event (answers persuader person how-to-give) (words "You may send a check or donate oonline.") (evidence E11) (turn 11))
    (event (asks-about person how-to-give) (words "So do i send a blank check or who do i make it out to?") (evidence E12) (turn 12))
    (event (asks-about person other-charities) (words "Any other good charities that i can donate to?") (evidence E13) (turn 14))
    (event (asks-about person recipient) (words "Yeah, i would love more information!") (evidence E14) (turn 16))
    (event (names-amount person 75) (words "How about i donate $75 now? Agreed?") (evidence E17) (turn 20)))
  (states
    (state (knows-of person helping-children-abroad) (words "So just like their commercials say") (evidence E15) (turn 18)))
  (preferences
    (preference (interested-in person charity) (words "I would love to") (evidence E3) (turn 2))
    (preference (pays-by person check) (words "So do i send a blank check or who do i make it out to?") (evidence E12) (turn 12) (hypothesis "'do i send a blank check' says the person would pay by check; other reading: only asks how a check would be made out")))
  (habits
    (habit (contributes-regularly person charity) (words "i normally donate around $75") (evidence E9) (turn 8)))
  (statements
    (judgment (approves person helping-children-abroad) (words "That's a good one") (evidence E5) (turn 4))
    (judgment (approves person helping-children-abroad) (words "That's great!") (evidence E16) (turn 20))
    (claim (gave-example others helping-children-abroad) (by persuader) (words "The average is $50.") (evidence E7) (turn 7))))
