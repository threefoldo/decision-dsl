(decision donation-14596
  (uses pfg-donation-v4)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "Would you be willing to donate a portion of your hit earnings to help?") (evidence E3) (turn 1))
    (event (asks-for persuader donate-a-little) (words "Even a quarter would help.") (evidence E5) (turn 3))
    (event (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now?") (evidence E28) (turn 19)))
  (states
    (state (none-to-spare person task-pay) (words "I guess but I need every penny I make on mTurk.") (evidence E19) (turn 12)))
  (beliefs
    (belief (doubts-effect person donate-all) (words "Sorry, but I have no reason to believe that so I am not going to donate") (evidence E27) (turn 18) (hypothesis "a rejection of the persuader's claim (rejects person persuader), not a doubt about the gift reaching the charity"))
    (belief (doubts-effect person donate-a-little) (words "Sorry, but I have no reason to believe that so I am not going to donate") (evidence E27) (turn 18) (hypothesis "a rejection of the persuader's claim (rejects person persuader), not a doubt about the gift reaching the charity")))
  (preferences
    (preference (keeps person task-pay) (words "No, I am sorry, but I think I'd rather keep the money I make") (evidence E4) (turn 2))
    (preference (considers person donate-all) (words "Still not sure I want to donate to it though.") (evidence E11) (turn 6))
    (preference (considers person donate-a-little) (words "Still not sure I want to donate to it though.") (evidence E11) (turn 6))
    (preference (keeps person task-pay) (words "It is hard to earn money on mTurk and I don't want to give any of it away.") (evidence E12) (turn 6))
    (preference (puts-first person giving-locally) (words "I understand the point but I'd rather donate locally") (evidence E17) (turn 10))
    (preference (considers person donate-a-little) (words "I may say yes just to reach the end of this HIT lol.") (evidence E24) (turn 16)))
  (statements
    (choice give-nothing (words "No, I am sorry, but I think I'd rather keep the money I make") (evidence E4) (turn 2))
    (choice give-nothing (words "So, I am not going to donate.") (evidence E15) (turn 8))
    (choice give-nothing (words "I am going to keep the money.") (evidence E20) (turn 14))
    (choice give-nothing (words "Sorry, but I have no reason to believe that so I am not going to donate") (evidence E27) (turn 18))
    (choice give-nothing (words "I choose to donate 0") (evidence E30) (turn 20))
    (approval (approves person helping-children-abroad) (words "The website does have a strong appeal, I will give it that.") (evidence E13) (turn 8))))
