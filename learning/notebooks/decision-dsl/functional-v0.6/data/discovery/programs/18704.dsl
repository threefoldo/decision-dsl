(decision donation-18704
  (uses discovered-v1)
  (events
    (event (has-given-to person helping-children-abroad) (words "I have that for monthly donation with them but I cancelled it at the moment since I just had a baby and trying to save money for my baby.") (evidence E8) (turn 8))
    (event (life-event person new-baby) (words "I have that for monthly donation with them but I cancelled it at the moment since I just had a baby and trying to save money for my baby.") (evidence E8) (turn 8))
    (event (stopped-giving person helping-children-abroad) (words "I have that for monthly donation with them but I cancelled it at the moment since I just had a baby and trying to save money for my baby.") (evidence E9) (turn 8) (because (life-event person new-baby) (committed-elsewhere person money)))
    (event (asks-for persuader donate-a-little) (words "Would you be willing to donate some of your earning from today's task to them today.") (evidence E10) (turn 9) (hypothesis "the words may instead be read as (asks-for-some persuader helping-children-abroad)") (alternative (asks-for-some persuader helping-children-abroad)))
    (event (asks-for persuader donate-a-little) (words "Are you sure even the little amount could help? And it will come right out of the pay you make from this task.") (evidence E13) (turn 11))
    (event (offers-to-match persuader) (words "And since you are willing to help I will match your donate with my pay also") (evidence E18) (turn 15)))
  (states
    (state (knows-of person helping-children-abroad) (words "Oh, I know that actually.") (evidence E7) (turn 8))
    (state (committed-elsewhere person money) (words "I have that for monthly donation with them but I cancelled it at the moment since I just had a baby and trying to save money for my baby.") (evidence E8) (turn 8) (because (life-event person new-baby)))
    (state (rapport-with person persuader) (words "Oh wonderful babies are amazing!") (evidence E11) (turn 10) (hypothesis "a feeling about babies, said in reply to the persuader's own children, not rapport"))
    (state (rapport-with person persuader) (words "oh wow! thank you!") (evidence E19) (turn 16)))
  (preferences
    (preference (moves-action-later person donate-a-little) (words "Maybe, not right now.") (evidence E12) (turn 10))
    (preference (moves-action-later person donate-all) (words "Maybe, not right now.") (evidence E12) (turn 10))
    (preference (values person helping-children) (words "Yes, they are definitely the future.") (evidence E20) (turn 18) (hypothesis "agreement with the persuader's 'our children are our future' may be politeness"))
    (preference (values person helping-children) (words "Yes, kids really change your perspective of life.") (evidence E21) (turn 20) (hypothesis "a remark about what parenthood does, not about helping children")))
  (habits
    (habit (seldom-gives person charity) (words "No, sorry I haven't had a thought of donating to a charity.") (evidence E5) (turn 4) (hypothesis "'haven't had a thought of donating' may mean not thinking of giving now; turn 8 reports a monthly gift")))
  (relations
    (relation (related-to person own-child cares-for) (words "I have that for monthly donation with them but I cancelled it at the moment since I just had a baby and trying to save money for my baby.") (evidence E8) (turn 8)))
  (statements
    (choice donate-a-little (words "okay lets do $1.") (evidence E14) (turn 12))
    (choice donate-a-little (words "Perfect! I will do that.") (evidence E17) (turn 14))))
