(decision donation-14596
  (uses discovered-v1)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "Would you be willing to donate a portion of your hit earnings to help?") (evidence E3) (turn 1))
    (event (asks-for persuader donate-a-little) (words "Even a quarter would help.") (evidence E5) (turn 3))
    (event (answers persuader person helping-children-abroad) (words "'The research team will collect all donations and send it to Save the Children.'") (evidence E9) (turn 5))
    (event (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now?") (evidence E28) (turn 19)))
  (states
    (state (knows-little-about person helping-children-abroad) (words "I don't know anything about this charity.") (evidence E6) (turn 4))
    (state (scarce-for person money) (words "It is hard to earn money on mTurk and I don't want to give any of it away.") (evidence E12) (turn 6))
    (state (none-to-spare person task-pay) (words "I guess but I need every penny I make on mTurk.") (evidence E19) (turn 12))
    (state (too-little-for-effort person task-pay) (words "50 minutes for 2 bucks...sheesh") (evidence E25) (turn 16)))
  (preferences
    (preference (keeps person task-pay) (words "It is hard to earn money on mTurk and I don't want to give any of it away.") (evidence E12) (turn 6) (because (scarce-for person money)))
    (preference (puts-first person local-causes) (words "I understand the point but I'd rather donate locally") (evidence E17) (turn 10))
    (preference (considers person donate-a-little) (words "I may say yes just to reach the end of this HIT lol.") (evidence E24) (turn 16) (because (aims-at person completing-the-task)))
    (preference (considers person donate-all) (words "I may say yes just to reach the end of this HIT lol.") (evidence E24) (turn 16) (because (aims-at person completing-the-task))))
  (goals
    (goal (aims-at person completing-the-task) (words "I may say yes just to reach the end of this HIT lol.") (evidence E24) (turn 16)))
  (statements
    (choice give-nothing (words "No, I am sorry, but I think I'd rather keep the money I make") (evidence E4) (turn 2))
    (choice give-nothing (words "So, I am not going to donate.") (evidence E15) (turn 8))
    (choice give-nothing (words "I am going to keep the money.") (evidence E20) (turn 14))
    (choice give-nothing (words "Sorry, but I have no reason to believe that so I am not going to donate") (evidence E27) (turn 18))
    (choice give-nothing (words "I choose to donate 0") (evidence E30) (turn 20))
    (reason (for E4) (keeps person task-pay) (words "No, I am sorry, but I think I'd rather keep the money I make") (evidence E4) (turn 2))
    (reason (for E15) (too-little-for-effort person task-pay) (words "I am already 20 minutes into this HIT though and earning less than 2 dollars for that time would be a waste for me.") (evidence E14) (turn 8))
    (reason (for E20) (not-expected-of person helping-children-abroad) (words "I wouldn't expect anyone working on mTurk to give away these hard earned pennies.") (evidence E21) (turn 14))
    (reason (for E20) (not-expected-of person helping-children-abroad) (words "If they are looking for people to be a part of the solution they should find people with money to burn") (evidence E22) (turn 14))
    (reason (for E27) (rejects person persuader) (words "Sorry, but I have no reason to believe that so I am not going to donate") (evidence E27) (turn 18))
    (judgment (doubts person helping-children-abroad) (words "I don't even know if it is a real charity.") (evidence E7) (turn 4))
    (judgment (doubts person helping-children-abroad) (words "Seems like something someone made up for this HIT.") (evidence E8) (turn 4))
    (judgment (approves person helping-children-abroad) (words "Ok that looks real to me lol.") (evidence E10) (turn 6))
    (judgment (approves person helping-children-abroad) (words "The website does have a strong appeal, I will give it that.") (evidence E13) (turn 8))))
