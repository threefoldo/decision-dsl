(decision donation-11953
  (uses pfg-donation-v4)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-for-some persuader helping-children-abroad) (words "I was wondering if I could talk to you about maybe donating to a charity called Save the Children?") (evidence E3) (turn 3))
    (fact (asks-for-some persuader helping-children-abroad) (words "Would you be willing to donate to the charity today?") (evidence E6) (turn 7))
    (fact (needed-for task-pay essentials) (words "I know, but I also need the money for gas.") (evidence E13) (turn 12))
    (fact (needed-for task-pay essentials) (words "I also need the money") (evidence E15) (turn 14))
    (fact (same-situation persuader person) (words "Yet, we are both here to make money.") (evidence E17) (turn 16))
    (fact (takes persuader donate-all) (words "I actually have donated my entire compensation for this task in order to help.") (evidence E19) (turn 17))
    (fact (contributes-regularly person charity) (words "I also help at homeless shelters, work at Salvations army without compensation.") (evidence E20) (turn 18) (hypothesis "helping elsewhere is only a reply to the charge of callousness, with no bearing on this gift"))
    (fact (says-covered person charity) (words "I also help at homeless shelters, work at Salvations army without compensation.") (evidence E20) (turn 18) (hypothesis "the words do not say the helping covers this; other reading: only a reply to the charge of callousness"))
    (fact (rejects person persuader) (words "Maybe you are getting something if I donate, but no.") (evidence E23) (turn 20) (hypothesis "a jab at the persuader, not a reason for the refusal")))
  (targets
    (target give-nothing (words "I think I will choose 0 at this time.") (evidence E9) (turn 8))
    (target give-nothing (words "Nope!") (evidence E22) (turn 20)))
  (statements
    (approval (approves person helping-children-abroad) (words "I think that charity is a good organization that helps children who have low resources") (evidence E5)))
  (answer-with most-specific-chain))
