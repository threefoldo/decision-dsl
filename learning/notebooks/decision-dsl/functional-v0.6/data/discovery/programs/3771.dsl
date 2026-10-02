(decision donation-3771
  (uses discovered-v1)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "I was wondering if you would like to donate some of your payment(between $0 and $2) to them?") (evidence E3) (turn 17) (hypothesis "the words may instead be read as (asks-for persuader donate-a-little)") (alternative (asks-for persuader donate-a-little)))
    (event (asks-about person use-of-gift) (words "Do you know what part of the charity my donation would go to?") (evidence E7) (turn 18))
    (event (answers persuader person use-of-gift) (words "I'm not sure but the research team will collect all donations and send it to Save the Children.") (evidence E8) (turn 19)))
  (states
    (state (knows-of person helping-children-abroad) (words "I sure have!") (evidence E4) (turn 16))
    (state (rapport-with person persuader) (words "Well, I couldn't be awesome without my awesome partner!") (evidence E13) (turn 22)))
  (actions
    (action (does persuader praises) (words "Great. Wow. You're awesome!") (evidence E12) (turn 21)))
  (statements
    (choice (one-of donate-all donate-a-little) (words "I sure would!") (evidence E5) (turn 18))
    (choice donate-a-little (words "I will donate a dollar!") (evidence E10) (turn 20))
    (judgment (approves person helping-children-abroad) (words "That sounds great!") (evidence E9) (turn 20))
    (claim (says-reaches-recipient persuader helping-children-abroad) (by persuader) (words "I'm not sure but the research team will collect all donations and send it to Save the Children.") (evidence E8) (turn 19))))
