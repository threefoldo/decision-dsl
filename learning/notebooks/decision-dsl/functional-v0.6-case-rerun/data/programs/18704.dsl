(decision donation-18704
  (uses pfg-donation-v5)
  (events
    (event (has-given-to person helping-children-abroad) (words "I have that for monthly donation with them but I cancelled it at the moment since I just had a baby and trying to save money for my baby.") (evidence E8) (turn 8))
    (event (stopped-giving person helping-children-abroad) (words "I have that for monthly donation with them but I cancelled it at the moment since I just had a baby and trying to save money for my baby.") (evidence E8) (turn 8) (because (life-event person new-baby) (committed-elsewhere person money)))
    (event (life-event person new-baby) (words "I have that for monthly donation with them but I cancelled it at the moment since I just had a baby and trying to save money for my baby.") (evidence E8) (turn 8))
    (event (asks-for-some persuader helping-children-abroad) (words "Would you be willing to donate some of your earning from today's task to them today.") (evidence E10) (turn 9))
    (event (asks-for persuader donate-a-little) (words "Are you sure even the little amount could help? And it will come right out of the pay you make from this task.") (evidence E13) (turn 11))
    (event (offers-to-match persuader) (words "And since you are willing to help I will match your donate with my pay also") (evidence E18) (turn 15)))
  (states
    (state (committed-elsewhere person money) (words "I have that for monthly donation with them but I cancelled it at the moment since I just had a baby and trying to save money for my baby.") (evidence E8) (turn 8) (because (life-event person new-baby))))
  (preferences
    (preference (moves-action-later person donate-all) (words "Maybe, not right now.") (evidence E12) (turn 10))
    (preference (moves-action-later person donate-a-little) (words "Maybe, not right now.") (evidence E12) (turn 10))
    (preference (values person helping-children) (words "Yes, they are definitely the future.") (evidence E20) (turn 18)))
  (statements
    (choice donate-a-little (words "okay lets do $1.") (evidence E14) (turn 12))
    (choice donate-a-little (words "Perfect! I will do that.") (evidence E17) (turn 14))))
