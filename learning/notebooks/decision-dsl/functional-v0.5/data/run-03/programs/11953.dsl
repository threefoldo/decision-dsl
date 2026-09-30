(decision donation-11953
  (uses pfg-donation-v4)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "I was wondering if I could talk to you about maybe donating to a charity called Save the Children?") (evidence E3) (turn 3))
    (event (asks-for-some persuader helping-children-abroad) (words "Would you be willing to donate to the charity today?") (evidence E6) (turn 7))
    (event (asks-for persuader donate-a-little) (words "Are you sure you won't even donate a quarter to help try to save a child's life?") (evidence E21) (turn 19))
    (event (asks-for-some persuader helping-children-abroad) (words "Would you donate if I could guarantee you that I was not getting any compensation?") (evidence E24) (turn 21)))
  (statements
    (choice give-nothing (words "I think I will choose 0 at this time.") (evidence E9) (turn 8))
    (choice give-nothing (words "Nope!") (evidence E22) (turn 20))
    (choice donate-all (by persuader) (words "I actually have donated my entire compensation for this task in order to help.") (evidence E19) (turn 17))
    (reason (for E9) (needed-for task-pay essentials) (words "I know, but I also need the money for gas.") (evidence E13) (turn 12))
    (reason (for E9) (needed-for task-pay essentials) (words "I also need the money") (evidence E15) (turn 14))
    (reason (for E9) (keeps person task-pay) (words "Yet, we are both here to make money.") (evidence E17) (turn 16))
    (reason (for E22) (suspects-gain person persuader) (words "Maybe you are getting something if I donate, but no.") (evidence E23) (turn 20))
    (judgment (approves person helping-children-abroad) (words "I think that charity is a good organization that helps children who have low resources") (evidence E5) (turn 6))
    (claim (contributes-regularly person charity) (words "I also help at homeless shelters, work at Salvations army without compensation.") (evidence E20) (turn 18))))
