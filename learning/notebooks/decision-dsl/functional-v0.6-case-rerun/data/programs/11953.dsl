(decision donation-11953
  (uses pfg-donation-v5)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "I was wondering if I could talk to you about maybe donating to a charity called Save the Children?") (evidence E3) (turn 3))
    (event (asks-for-some persuader helping-children-abroad) (words "Would you be willing to donate to the charity today?") (evidence E6) (turn 7))
    (event (takes persuader donate-all) (words "I actually have donated my entire compensation for this task in order to help.") (evidence E19) (turn 17))
    (event (asks-for persuader donate-a-little) (words "Are you sure you won't even donate a quarter to help try to save a child's life?") (evidence E21) (turn 19))
    (event (asks-for-some persuader helping-children-abroad) (words "Would you donate if I could guarantee you that I was not getting any compensation?") (evidence E24) (turn 21)))
  (states
    (state (needed-for task-pay essentials) (words "I know, but I also need the money for gas.") (evidence E13) (turn 12))
    (state (needed-for task-pay essentials) (words "I also need the money") (evidence E15) (turn 14))
    (state (same-situation persuader person) (words "Yet, we are both here to make money.") (evidence E17) (turn 16) (hypothesis "they take the task as a way to earn money, not a gift decision: (takes-task-as person making-money)")))
  (beliefs
    (belief (says-covered person charity) (words "I also help at homeless shelters, work at Salvations army without compensation.") (evidence E20) (turn 18) (hypothesis "only a reply to the charge of callousness; the words do not say the volunteering covers this gift")))
  (preferences
    (preference (rejects person persuader) (words "Maybe you are getting something if I donate, but no.") (evidence E23) (turn 20) (hypothesis "a jab at the persuader, not a reason for the refusal")))
  (habits
    (habit (contributes-regularly person charity) (words "I also help at homeless shelters, work at Salvations army without compensation.") (evidence E20) (turn 18)))
  (statements
    (choice give-nothing (words "I think I will choose 0 at this time.") (evidence E9) (turn 8))
    (choice give-nothing (words "Nope!") (evidence E22) (turn 20))
    (approval (approves person helping-children-abroad) (words "I think that charity is a good organization that helps children who have low resources") (evidence E5) (turn 6))))
