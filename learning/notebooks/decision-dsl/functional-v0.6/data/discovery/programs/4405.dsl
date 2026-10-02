(decision donation-4405
  (uses discovered-v1)
  (events
    (event (takes persuader donate-a-little) (words "i like to donate about 0.50 cents towards the organization") (evidence E7) (turn 11)))
  (events
    (event (asks-about person persuader-gift) (words "How much would you like to donate?") (evidence E6) (turn 10))
    (event (asks-for persuader donate-a-little) (words "And for save the children I try and encourage everyone to make even a small donation to help children out.") (evidence E8) (turn 13) (hypothesis "the words may instead be read as (asks-for-some persuader helping-children-abroad)") (alternative (asks-for-some persuader helping-children-abroad)))
    (event (asks-for-some persuader helping-children-abroad) (words "How much would you donate?") (evidence E10) (turn 15))
    (event (answers persuader person donate-a-little) (words "Yes, that is adequate") (evidence E14) (turn 17))
    (event (asks-about person gift-delivery) (words "Do you think the money will get sent right aay?") (evidence E16) (turn 18))
    (event (answers persuader person gift-delivery) (words "I think it would be sent the same day to Save the Children") (evidence E17) (turn 19)))
  (states
    (state (worries-too-little person donate-a-little) (words "Is that going to be enough?") (evidence E13) (turn 16))
    (state (feels-good-about person helping-children-abroad) (words "Oh great I am glad to be helping out it makes me so happy.") (evidence E15) (turn 18))
    (state (feels-good-about person helping-children-abroad) (words "I am very glad to hear this about the charity.") (evidence E18) (turn 20)))
  (preferences
    (preference (interested-in person helping-children-abroad) (words "Yes, oh I would like to donate as well.") (evidence E9) (turn 14) (hypothesis "a commitment to give with no amount (choice donate), as steps 2 and 3 typed it")))
  (actions
    (action (does person raises-giving) (words "Hey are you interested in making a donation to Save the Children?") (evidence E3) (turn 8)))
  (statements
    (choice donate-a-little (by persuader) (words "i like to donate about 0.50 cents towards the organization") (evidence E7) (turn 11))
    (choice donate-a-little (words "I think I would also like to donate .50.") (evidence E11) (turn 16))
    (judgment (approves person helping-children-abroad) (words "Yes, I feel the exact same way too!") (evidence E5) (turn 10))
    (claim (says-right persuader helping-children-abroad) (by persuader) (words "Yes I believe that making a donation to save the children is moral and helps children that are in need of clothing food and shelter") (evidence E4) (turn 9))
    (claim (small-is-enough persuader helping-children-abroad) (by persuader) (words "Yes, that is adequate") (evidence E14) (turn 17))
    (claim (says-reaches-recipient persuader helping-children-abroad) (by persuader) (words "I think it would be sent the same day to Save the Children") (evidence E17) (turn 19))))
