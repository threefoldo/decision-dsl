(decision donation-17913
  (uses discovered-v1)
  (events
    (event (asks-about person recipient-quality) (words "Are they good?") (evidence E9) (turn 6))
    (event (answers persuader person recipient-quality) (words "Yes, very, they help a lot of children around the world and work hand in hand with UNICEF") (evidence E10) (turn 7))
    (event (asks-about person share-reaching-recipients) (words "For every $1 donation, how much will they spent on children?") (evidence E12) (turn 8))
    (event (asks-about person administration-cost) (words "how much will they spend on administration?") (evidence E13) (turn 8))
    (event (answers persuader person share-reaching-recipients) (words "Most of it, around 95 cents of every dollar is spent on children") (evidence E14) (turn 9))
    (event (asks-for-some persuader helping-children-abroad) (words "So, would you like to cooperate with this organization?") (evidence E16) (turn 11))
    (event (asks-for-some persuader helping-children-abroad) (words "You can feel free to donate as much as you want, the research team will collect the donations and send it to Save The Children") (evidence E18) (turn 13))
    (event (asks-about person recipient-website) (words "what is the website for this organization?") (evidence E25) (turn 20)))
  (states
    (state (located-in person home-region) (words "I am in Mclean, virginia") (evidence E24) (turn 18)))
  (beliefs
    (belief (believes-effective person donate-a-little) (words "yes. that is true.") (evidence E22) (turn 16) (hypothesis "agreement with the persuader's 'every dollar counts' may be politeness, not a view the person holds")))
  (preferences
    (preference (interested-in person helping-children-abroad) (words "sure. I would like to") (evidence E17) (turn 12)))
  (habits
    (habit (contributes-regularly person charity) (words "yes") (evidence E5) (turn 2) (hypothesis "'cooperate with a nonprofit' may mean volunteering, not giving money"))
    (habit (contributes-regularly person helping-children) (words "yes. they are helping sick children.") (evidence E6) (turn 4) (hypothesis "'cooperate with a nonprofit' may mean volunteering, not giving money")))
  (statements
    (choice donate-a-little (words "I can donate $1") (evidence E19) (turn 14))
    (judgment (approves person helping-children-abroad) (words "that is good.") (evidence E11) (turn 8))
    (judgment (approves person helping-children-abroad) (words "that is good.") (evidence E15) (turn 10))))
