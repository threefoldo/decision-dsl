(decision donation-14596
  (uses pfg-donation-v4)
  (events
    (event (asks-for persuader donate-a-little) (words "Would you be willing to donate a portion of your hit earnings to help?") (evidence E3) (turn 1) (hypothesis "the words may instead be read as (asks-for-some persuader helping-children-abroad)") (alternative (asks-for-some persuader helping-children-abroad)))
    (event (asks-for persuader donate-a-little) (words "Even a quarter would help.") (evidence E5) (turn 3))
    (event (asks-for persuader donate-a-little) (words "You could think of donating even a quarter as a good bit of karma.") (evidence E18) (turn 11))
    (event (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now?") (evidence E28) (turn 19)))
  (states
    (state (none-to-spare person task-pay) (words "I guess but I need every penny I make on mTurk.") (evidence E19) (turn 12)))
  (preferences
    (preference (keeps person task-pay) (words "It is hard to earn money on mTurk and I don't want to give any of it away.") (evidence E12) (turn 6))
    (preference (puts-first person helping-locally) (words "I understand the point but I'd rather donate locally") (evidence E17) (turn 10)))
  (statements
    (choice give-nothing (words "No, I am sorry, but I think I'd rather keep the money I make") (evidence E4) (turn 2))
    (choice give-nothing (words "So, I am not going to donate.") (evidence E15) (turn 8))
    (choice give-nothing (words "I am going to keep the money.") (evidence E20) (turn 14))
    (choice give-nothing (words "Sorry, but I have no reason to believe that so I am not going to donate") (evidence E27) (turn 18))
    (choice give-nothing (words "I choose to donate 0") (evidence E30) (turn 20))
    (reason (for E4) (keeps person task-pay) (words "No, I am sorry, but I think I'd rather keep the money I make") (evidence E4) (turn 2))
    (reason (for E15) (keeps person task-pay) (words "I am already 20 minutes into this HIT though and earning less than 2 dollars for that time would be a waste for me.") (evidence E14) (turn 8))
    (reason (for E27) (doubts-effect person donate-all) (words "Sorry, but I have no reason to believe that so I am not going to donate") (evidence E27) (turn 18))
    (reason (for E27) (doubts-effect person donate-a-little) (words "Sorry, but I have no reason to believe that so I am not going to donate") (evidence E27) (turn 18))
    (judgment (doubts person helping-children-abroad) (words "I don't even know if it is a real charity.") (evidence E7) (turn 4))
    (judgment (doubts person helping-children-abroad) (words "Seems like something someone made up for this HIT.") (evidence E8) (turn 4))
    (judgment (approves person helping-children-abroad) (words "Ok that looks real to me lol.") (evidence E10) (turn 6))
    (judgment (approves person helping-children-abroad) (words "The website does have a strong appeal, I will give it that.") (evidence E13) (turn 8))))
