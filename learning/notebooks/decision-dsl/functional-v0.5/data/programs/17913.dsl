(decision donation-17913
  (uses pfg-donation-v4)
  (events
    (event (asks-about person recipient-quality) (words "Are they good?") (evidence E9) (turn 6))
    (event (asks-about person share-to-children) (words "For every $1 donation, how much will they spent on children?") (evidence E12) (turn 8))
    (event (asks-about person administration-cost) (words "how much will they spend on administration?") (evidence E13) (turn 8))
    (event (asks-for-some persuader helping-children-abroad) (words "So, would you like to cooperate with this organization?") (evidence E16) (turn 11))
    (event (asks-for-some persuader helping-children-abroad) (words "You can feel free to donate as much as you want, the research team will collect the donations and send it to Save The Children") (evidence E18) (turn 13))
    (event (asks-about person website) (words "what is the website for this organization?") (evidence E25) (turn 20)))
  (beliefs
    (belief (believes-effective person donate-a-little) (words "yes. that is true.") (evidence E22) (turn 16) (hypothesis "agreement with the persuader's 'That would be perfect' about this $1: a judgment of this gift, (approves person donate-a-little), not a general view")))
  (preferences
    (preference (interested-in person helping-children-abroad) (words "sure. I would like to") (evidence E17) (turn 12)))
  (habits
    (habit (contributes-regularly person charity) (words "yes") (evidence E5) (turn 2))
    (habit (contributes-regularly person helping-children) (words "yes. they are helping sick children.") (evidence E6) (turn 4)))
  (statements
    (choice donate-a-little (words "I can donate $1") (evidence E19) (turn 14))
    (judgment (approves person helping-children-abroad) (words "that is good.") (evidence E11) (turn 8))
    (judgment (approves person helping-children-abroad) (words "that is good.") (evidence E15) (turn 10))
    (claim (says "the persuader knows an organization that helps sick children and also children without food, home or schooling") (by persuader) (words "Well, I know an organization that not only cares about sick children, but also for those who don't have anything to eat nor a place to live or study") (evidence E7) (turn 5))
    (claim (says "the organization helps many children around the world and works with UNICEF") (by persuader) (words "Yes, very, they help a lot of children around the world and work hand in hand with UNICEF") (evidence E10) (turn 7))
    (claim (says "about 95 cents of every dollar is spent on children") (by persuader) (words "Most of it, around 95 cents of every dollar is spent on children") (evidence E14) (turn 9))
    (claim (says "every dollar counts in helping children in need") (by persuader) (words "That would be perfect, every dollar count when it comes to help those in need, specially the children") (evidence E21) (turn 15))))
