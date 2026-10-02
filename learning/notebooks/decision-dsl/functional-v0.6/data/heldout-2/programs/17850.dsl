(decision donation-17850
  (uses discovered-v1)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "Would you like to consider donating some or all of you income to the Save the Children charity?") (evidence E2) (turn 1))
    (event (asks-for-some persuader helping-children-abroad) (words "How much of your earnings would you consider donating to these poor needy children?") (evidence E3) (turn 3))
    (event (asks-about person persuader-giving) (words "Are you donating?") (evidence E7) (turn 4))
    (event (asks-about person share-reaching-recipients) (words "what percent of donations actually go to the children?") (evidence E9) (turn 8))
    (event (claims-effective persuader helping-children-abroad) (words "86% goes to program services for the children, 9% goes to fundraising for them, and 5% goes to general management") (evidence E19) (turn 9))
    (event (answers persuader person share-reaching-recipients) (words "86% goes to program services for the children, 9% goes to fundraising for them, and 5% goes to general management") (evidence E19) (turn 9))
    (event (asks-about person persuader-knowledge) (words "how are you so familiar with the charity?") (evidence E10) (turn 10))
    (event (asks-about person persuader-giving) (words "How much do you donate annually?") (evidence E11) (turn 12))
    (event (asks-about person persuader-giving) (words "what percent would you say or how much monthly (if you don't mind me asking :) )") (evidence E12) (turn 14))
    (event (gave-example persuader helping-children-abroad) (words "I donate 55% of my income.") (evidence E20) (turn 15))
    (event (asks-about person persuader-volunteering) (words "Do you volunteer with the charity?") (evidence E13) (turn 18))
    (event (asks-for persuader donate-a-little) (words "Would you consider donating $.60?") (evidence E22) (turn 21)))
  (states
    (state (knows-little-about person helping-children-abroad) (words "I'm not familiar with the charity, so I wouldn't give much because I'm not sure how much actually goes to the children.") (evidence E5) (turn 4))
    (state (means-limited person money) (words "I barely have enough for myself at the end of the month.") (evidence E17) (turn 16)))
  (beliefs
    (belief (distrusts person charity) (words "Some tend to give those who run their non-profs large salaries while only giving a smaller percent to the recipients of their funds") (evidence E8) (turn 6) (hypothesis "said of 'some' non-profits, not a distrust of the whole kind; read so, no item")))
  (preferences
    (preference (considers person donate-a-little) (words "I might consider that") (evidence E4) (turn 2))
    (preference (considers person donate-all) (words "I might consider that") (evidence E4) (turn 2))
    (preference (gives-only-little person helping-children-abroad) (words "I'm not familiar with the charity, so I wouldn't give much because I'm not sure how much actually goes to the children.") (evidence E5) (turn 4) (because (knows-little-about person helping-children-abroad) (doubts person helping-children-abroad)))
    (preference (considers person donate-a-little) (words "I would consider $.50.") (evidence E6) (turn 4)))
  (habits
    (habit (researches-first person charity) (words "that's wonderful, but when I donate to charity I like to look at how their donations are used.") (evidence E16) (turn 6))
    (habit (contributes-regularly person charity) (words "I would say I donate maybe $200 annually to charities which is a tiny portion of my income.") (evidence E18) (turn 16)))
  (relations
    (relation (related-to persuader helping-children-abroad volunteers-for) (words "I do mainly fundraising and outreach to increase awareness") (evidence E21) (turn 19)))
  (statements
    (choice donate-a-little (words "that's awesome, so maybe I'll donate $.50") (evidence E14) (turn 20))
    (reason (for E14) (gives-only-little person helping-children-abroad) (words "I'm not familiar with the charity, so I wouldn't give much because I'm not sure how much actually goes to the children.") (evidence E5) (turn 4))
    (judgment (doubts person helping-children-abroad) (words "I'm not familiar with the charity, so I wouldn't give much because I'm not sure how much actually goes to the children.") (evidence E5) (turn 4))
    (judgment (approves person helping-children-abroad) (words "that's wonderful, but when I donate to charity I like to look at how their donations are used.") (evidence E16) (turn 6))))
