(decision donation-11953
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-for-some persuader helping-children-abroad) (words "Would you be willing to donate to the charity today? The donation will be directly deducted from your task payment. You can choose any amount from 0 to all of your payment.") (evidence E5) (turn 7))
    (fact (needed-for task-pay essentials) (words "I know, but I also need the money for gas.") (evidence E10) (turn 12) (hypothesis "gas is taken as an essential; it may be an ordinary spending plan rather than a need"))
    (fact (needed-for task-pay essentials) (words "I know, but still. I also need the money") (evidence E12) (turn 14) (hypothesis "'I also need the money' repeats the need; whether it is for essentials rests on E10"))
    (fact (keeps person task-pay) (words "Yet, we are both here to make money. I do not see you donating your compensation.") (evidence E14) (turn 16))
    (fact (contributes-regularly person helping-the-homeless) (words "I also help at homeless shelters, work at Salvations army without compensation.") (evidence E16) (turn 18))
    (fact (asks-for persuader donate-a-little) (words "Are you sure you won't even donate a quarter to help try to save a child's life?") (evidence E17) (turn 19))
    (fact (rejects person persuader) (words "Nope! Thanks. Maybe you are getting something if I donate, but no.") (evidence E18) (turn 20) (hypothesis "a real suspicion that the persuader profits; it may be a reason reached for only after the pressure and accusation")))
  (targets
    (target give-nothing (words "I think I will choose 0 at this time. Thank you!") (evidence E6) (turn 8))
    (target give-nothing (words "Nope! Thanks. Maybe you are getting something if I donate, but no.") (evidence E18) (turn 20)))
  (statements
    (approval (approves person helping-children-abroad) (words "I agree. I think that charity is a good organization that helps children who have low resources") (evidence E4)))
  (answer-with most-specific-chain))
