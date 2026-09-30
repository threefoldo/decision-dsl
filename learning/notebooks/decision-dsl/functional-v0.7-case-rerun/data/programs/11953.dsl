(decision donation-11953
  (uses pfg-donation-v6)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "I was wondering if I could talk to you about maybe donating to a charity called Save the Children?") (evidence E3) (turn 3))
    (event (asks-for-some persuader helping-children-abroad) (words "Would you be willing to donate to the charity today?") (evidence E6) (turn 7))
    (event (asks-for-some persuader helping-children-abroad) (words "What can I do to help convince you to make a donation at this time?") (evidence E10) (turn 9))
    (event (asks-for persuader donate-a-little) (words "Are you sure you won't even donate a quarter to help try to save a child's life?") (evidence E21) (turn 19)))
  (states
    (state (needed-for task-pay essentials) (words "I know, but I also need the money for gas.") (evidence E13) (turn 12) (hypothesis "gas read as an essential; it may be a want the person ranks above the gift"))
    (state (needed-for task-pay essentials) (words "I also need the money") (evidence E15) (turn 14))
    (state (same-situation persuader person) (words "Yet, we are both here to make money.") (evidence E17) (turn 16)))
  (habits
    (habit (contributes-regularly person charity) (words "I also help at homeless shelters, work at Salvations army without compensation.") (evidence E20) (turn 18) (hypothesis "volunteer work, not money, said in reply to the charge of callousness; it may have no bearing on this gift")))
  (statements
    (choice give-nothing (words "I think I will choose 0 at this time.") (evidence E9) (turn 8))
    (choice donate-all (by persuader) (words "I actually have donated my entire compensation for this task in order to help.") (evidence E19) (turn 17))
    (choice give-nothing (words "Nope!") (evidence E22) (turn 20))
    (reason (for E9) (says "needs the money for gas") (words "I know, but I also need the money for gas.") (evidence E13) (turn 12))
    (reason (for E9) (says "needs the money") (words "I also need the money") (evidence E15) (turn 14))
    (reason (for E9) (says "the persuader does not give their own pay either") (words "I do not see you donating your compensation.") (evidence E18) (turn 16))
    (reason (for E22) (says "suspects the persuader gains something if they donate") (words "Maybe you are getting something if I donate, but no.") (evidence E23) (turn 20))
    (judgment (approves person helping-children-abroad) (words "I think that charity is a good organization that helps children who have low resources") (evidence E5) (turn 6))
    (claim (says "2 dollars given to this charity can help buy a vaccine for two children") (by persuader) (words "2 dollars given to this charity can help buy a vaccine for two children.") (evidence E12) (turn 11))
    (claim (says "2 dollars buys little gas and can save a life") (by persuader) (words "How much money will 2 dollars get you for gas though, when it can literally save someone's life?") (evidence E14) (turn 13))))
