(decision donation-3751
  (uses discovered-v1)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "Would you like to donate to the save the children charity?") (evidence E2) (turn 1))
    (event (asks-about person helping-children-abroad) (words "What kinds of things does the charity do?") (evidence E6) (turn 2))
    (event (answers persuader person helping-children-abroad) (words "This charity aids in helping children with food and shelter that are in need.") (evidence E19) (turn 3))
    (event (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now?") (evidence E3) (turn 5))
    (event (asks-about person helping-children-abroad) (words "What percentage of a donation goes directly to helping the kids?") (evidence E7) (turn 6))
    (event (claims-effective persuader helping-children-abroad) (words "100% my friend.") (evidence E20) (turn 7))
    (event (asks-about person helping-children-abroad) (words "It is only a one time donation, correct?") (evidence E8) (turn 8))
    (event (points-to-need persuader helping-children-abroad) (words "There are many children out there in need.") (evidence E21) (turn 9))
    (event (asks-about person helping-children-abroad) (words "Does it help children all over the world or is it based in one certain country?") (evidence E9) (turn 12))
    (event (answers person persuader helping-children-abroad) (words "I do not know of anyone the charity has helped.") (evidence E12) (turn 12))
    (event (has-given-to person crowdfunding) (words "I have donated to some different go fund me  campaings.") (evidence E17) (turn 14))
    (event (has-given-to person charity) (words "I have also donated to different charities that collect outside of stores.") (evidence E18) (turn 14))
    (event (claims-effective persuader helping-children-abroad) (words "Your donation will help.") (evidence E22) (turn 15))
    (event (acknowledges-gift persuader person) (words "I want to thank you for your donation today.") (evidence E23) (turn 19)))
  (states
    (state (means-limited person money) (words "I am glad my donation will help but I wish I could help more.") (evidence E13) (turn 16) (hypothesis "a courteous remark with no limit behind it"))
    (state (feels-duty person charity) (words "We all need to do our part to help those that are struggling.") (evidence E14) (turn 18)))
  (preferences
    (preference (interested-in person helping-children-abroad) (words "I would like to donate.") (evidence E10) (turn 4)))
  (statements
    (choice donate-a-little (words "I guess I will donate 1.00.") (evidence E11) (turn 10))
    (reason (for E11) (means-limited person money) (words "I am glad my donation will help but I wish I could help more.") (evidence E13) (turn 16))
    (reason (for E11) (feels-duty person charity) (words "We all need to do our part to help those that are struggling.") (evidence E14) (turn 18))
    (judgment (approves person donate-a-little) (words "I am glad my donation will help but I wish I could help more.") (evidence E13) (turn 16))))
