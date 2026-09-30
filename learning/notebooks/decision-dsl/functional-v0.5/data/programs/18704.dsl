(decision donation-18704
  (uses pfg-donation-v4)
  (events
    (event (has-given-to person helping-children-abroad) (words "I have that for monthly donation with them but I cancelled it at the moment since I just had a baby and trying to save money for my baby.") (evidence E8) (turn 8))
    (event (asks-for-some persuader helping-children-abroad) (words "Would you be willing to donate some of your earning from today's task to them today.") (evidence E10) (turn 9))
    (event (asks-for persuader donate-a-little) (words "Are you sure even the little amount could help? And it will come right out of the pay you make from this task.") (evidence E13) (turn 11))
    (event (offers-to-match persuader) (words "And since you are willing to help I will match your donate with my pay also") (evidence E18) (turn 15)))
  (states
    (state (committed-elsewhere person money) (words "I have that for monthly donation with them but I cancelled it at the moment since I just had a baby and trying to save money for my baby.") (evidence E8) (turn 8) (hypothesis "the baby's needs are essentials: (needed-for money essentials)")))
  (preferences
    (preference (moves-action-later person donate-all) (words "Maybe, not right now.") (evidence E12) (turn 10))
    (preference (moves-action-later person donate-a-little) (words "Maybe, not right now.") (evidence E12) (turn 10))
    (preference (values person helping-children) (words "Yes, they are definitely the future.") (evidence E20) (turn 18))
    (preference (values person helping-children) (words "Yes, kids really change your perspective of life.") (evidence E21) (turn 20) (hypothesis "a remark about what having children does to a parent, not valuing help for children")))
  (habits
    (habit (seldom-gives person charity) (words "No, sorry I haven't had a thought of donating to a charity.") (evidence E5) (turn 4) (hypothesis "a slip, or 'not giving now': turn 8 says they gave monthly to this very charity until recently")))
  (statements
    (choice donate-a-little (words "okay lets do $1.") (evidence E14) (turn 12))
    (choice donate-a-little (words "Perfect! I will do that.") (evidence E17) (turn 14))))
