(decision donation-18704
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (seldom-gives person charity) (words "No, sorry I haven't had a thought of donating to a charity.") (evidence E2) (turn 4) (hypothesis "Turn 8 says the person had a monthly donation to this charity; turn 4 may mean only that giving was not on their mind now."))
    (fact (has-given-to person helping-children-abroad) (words "I have that for monthly donation with them but I cancelled it at the moment") (evidence E5) (turn 8))
    (fact (keeps person money) (words "since I just had a baby and trying to save money for my baby.") (evidence E6) (turn 8) (hypothesis "Saving for the baby may be money needed for the baby's essentials (needed-for money essentials), a limit rather than a preference."))
    (fact (asks-for-some persuader helping-children-abroad) (words "Babies are wonderful. I have 2 children of my own. Would you be willing to donate some of your earning from today's task to them today.") (evidence E7) (turn 9))
    (fact (moves-action-later person donate-all) (words "Maybe, not right now.") (evidence E8) (turn 10))
    (fact (moves-action-later person donate-a-little) (words "Maybe, not right now.") (evidence E8) (turn 10))
    (fact (asks-for persuader donate-a-little) (words "Are you sure even the little amount could help? And it will come right out of the pay you make from this task.") (evidence E9) (turn 11))
    (fact (offers-to-match persuader) (words "since you are willing to help I will match your donate with my pay also") (evidence E12) (turn 15))
    (fact (values person helping-children) (words "Yes, kids really change your perspective of life. They are so innocent and we can all learn from them.") (evidence E14) (turn 20)))
  (targets
    (target donate-a-little (words "okay lets do $1.") (evidence E10) (turn 12)))
  (statements
)
  (answer-with most-specific-chain))
