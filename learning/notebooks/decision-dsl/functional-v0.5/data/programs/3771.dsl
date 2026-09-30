(decision donation-3771
  (uses pfg-donation-v4)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "I was wondering if you would like to donate some of your payment(between $0 and $2) to them?") (evidence E3) (turn 17))
    (event (asks-about person gift-use) (words "Do you know what part of the charity my donation would go to?") (evidence E7) (turn 18)))
  (preferences
    (preference (interested-in person helping-children-abroad) (words "I sure would!") (evidence E5) (turn 18)))
  (statements
    (choice donate-a-little (words "I will donate a dollar!") (evidence E10) (turn 20))
    (judgment (approves person helping-children-abroad) (words "That sounds great!") (evidence E9) (turn 20))
    (claim (says "the research team will collect all donations and send them to Save the Children (not sure which part of the charity)") (by persuader) (words "I'm not sure but the research team will collect all donations and send it to Save the Children.") (evidence E8) (turn 19))))
