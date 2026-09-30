(decision donation-14596
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (keeps person task-pay) (words "Still not sure I want to donate to it though.  It is hard to earn money on mTurk and I don't want to give any of it away.") (evidence E7) (turn 6))
    (fact (none-to-spare person task-pay) (words "I guess but I need every penny I make on mTurk.") (evidence E11) (turn 12))
    (fact (doubts-effect person donate-all) (words "Sorry, but I have no reason to believe that so I am not going to donate") (evidence E16) (turn 18) (hypothesis "a real doubt that the gift reaches the charity (the E4 doubt returning); alternatively only a final reason to close off asking"))
    (fact (doubts-effect person donate-a-little) (words "Sorry, but I have no reason to believe that so I am not going to donate") (evidence E16) (turn 18) (hypothesis "same as for donate-all"))
    (fact (rejects person persuader) (words "Sorry, but I have no reason to believe that so I am not going to donate") (evidence E16) (turn 18))
    (fact (requires person local) (words "I understand the point but I'd rather donate locally") (evidence E10) (turn 10))
    (fact (rejects person persuader) (words "I am going to keep the money.  Sorry.  I wouldn't expect anyone working on mTurk to give away these hard earned pennies.  If they are looking for people to be a part of the solution they should find people with money to burn") (evidence E12) (turn 14))
    (fact (asks-for persuader donate-a-little) (words "Would you be willing to donate a portion of your hit earnings to help?") (evidence E2) (turn 1))
    (fact (asks-for-some persuader helping-children-abroad) (words "You can choose any amount from $0 to all your payment ($2)?") (evidence E17) (turn 19)))
  (targets
    (target give-nothing (words "No, I am sorry, but I think I'd rather keep the money I make") (evidence E3) (turn 2))
    (target give-nothing (words "I am already 20 minutes into this HIT though and earning less than 2 dollars for that time would be a waste for me.  So, I am not going to donate.") (evidence E9) (turn 8))
    (target give-nothing (words "I am going to keep the money.  Sorry.  I wouldn't expect anyone working on mTurk to give away these hard earned pennies.  If they are looking for people to be a part of the solution they should find people with money to burn") (evidence E12) (turn 14))
    (target give-nothing (words "I choose to donate 0") (evidence E18) (turn 20)))
  (statements
)
  (answer-with most-specific-chain))
