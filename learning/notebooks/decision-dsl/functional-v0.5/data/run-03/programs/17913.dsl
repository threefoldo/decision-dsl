(decision donation-17913
  (uses pfg-donation-v4)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "So, would you like to cooperate with this organization?") (evidence E16) (turn 11))
    (event (asks-for-some persuader helping-children-abroad) (words "You can feel free to donate as much as you want, the research team will collect the donations and send it to Save The Children") (evidence E18) (turn 13)))
  (beliefs
    (belief (believes-effective person donate-a-little) (words "yes. that is true.") (evidence E22) (turn 16) (hypothesis "polite assent to the persuader's 'every dollar count', not the person's own view")))
  (preferences
    (preference (interested-in person helping-children-abroad) (words "sure. I would like to") (evidence E17) (turn 12)))
  (habits
    (habit (contributes-regularly person charity) (words "yes") (evidence E5) (turn 2))
    (habit (contributes-regularly person helping-children) (words "yes. they are helping sick children.") (evidence E6) (turn 4)))
  (statements
    (choice donate-a-little (words "I can donate $1") (evidence E19) (turn 14))
    (judgment (approves person helping-children-abroad) (words "that is good.") (evidence E11) (turn 8))
    (judgment (approves person helping-children-abroad) (words "that is good.") (evidence E15) (turn 10))))
