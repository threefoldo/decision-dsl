(decision donation-19781
  (uses discovered-v1)
  (events
    (event (asks-about person helping-children) (words "Do you know children's charity?") (evidence E2) (turn 4))
    (event (asks-about person helping-children) (words "Please explain me.") (evidence E3) (turn 6))
    (event (asks-about person persuader-giving) (words "Do you donate a children's charity?") (evidence E4) (turn 8))
    (event (asks-about person persuader-giving) (words "How much amount you donate charity?") (evidence E5) (turn 10))
    (event (gave-example persuader helping-children) (words "I forget I approximately donate 30 dollars.") (evidence E6) (turn 11))
    (event (claims-amount persuader 30) (words "I forget I approximately donate 30 dollars.") (evidence E6) (turn 11))
    (event (asks-about person persuader-giving) (words "Are you donate regularly?") (evidence E7) (turn 12))
    (event (asks-about person use-of-proceeds) (words "Did you think the donation will reach children's charity?") (evidence E8) (turn 14))
    (event (answers persuader person use-of-proceeds) (words "Yes sure I made in transaction to the Charity.") (evidence E9) (turn 15))
    (event (answered-satisfactorily person use-of-proceeds) (words "Oh! That's nice. I like your explain very  much.") (evidence E10) (turn 16))
    (event (asks-for-some persuader helping-children-abroad) (words "Will you like to donate.") (evidence E1) (turn 17))
    (event (leaves-undecided person) (words "Yes, I like to donate.") (evidence E12) (turn 18)))
  (states
    (state (rapport-with person persuader) (words "Oh! That's nice. I like your explain very  much.") (evidence E10) (turn 16)))
  (preferences
    (preference (interested-in person helping-children) (words "Yes, I like to donate.") (evidence E11) (turn 18))))
