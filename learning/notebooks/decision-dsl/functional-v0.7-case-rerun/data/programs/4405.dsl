(decision donation-4405
  (uses pfg-donation-v6)
  (events
    (event (asks-about person persuader-amount) (words "How much would you like to donate?") (evidence E6) (turn 10))
    (event (asks-for persuader donate-a-little) (words "And for save the children I try and encourage everyone to make even a small donation to help children out.") (evidence E8) (turn 13) (hypothesis "the words may instead be read as (asks-for-some persuader helping-children-abroad) : an encouragement to everyone to give, naming no option") (alternative (asks-for-some persuader helping-children-abroad) : an encouragement to everyone to give, naming no option))
    (event (asks-for-some persuader helping-children-abroad) (words "How much would you donate?") (evidence E10) (turn 15))
    (event (asks-about person sending-time) (words "Do you think the money will get sent right aay?") (evidence E16) (turn 18)))
  (states
    (state (worries-too-little person donate-a-little) (words "Is that going to be enough?") (evidence E13) (turn 16) (hypothesis "only a question about sufficiency, not a worry (the question at once follows the stated amount)")))
  (preferences
    (preference (interested-in person helping-children-abroad) (words "Hey are you interested in making a donation to Save the Children?") (evidence E3) (turn 8) (hypothesis "the persuadee raising the donation may be only playing the asker's part (roles look swapped), not their own interest"))
    (preference (interested-in person helping-children-abroad) (words "Yes, oh I would like to donate as well.") (evidence E9) (turn 14)))
  (statements
    (choice donate-a-little (by persuader) (words "i like to donate about 0.50 cents towards the organization") (evidence E7) (turn 11))
    (choice donate-a-little (words "I think I would also like to donate .50.") (evidence E11) (turn 16))
    (judgment (approves person helping-children-abroad) (words "Yes, I feel the exact same way too!") (evidence E5) (turn 10))
    (claim (says "donating to Save the Children is moral and helps children in need of clothing, food and shelter") (by persuader) (words "Yes I believe that making a donation to save the children is moral and helps children that are in need of clothing food and shelter") (evidence E4) (turn 9))
    (claim (says "$0.50 is adequate") (by persuader) (words "Yes, that is adequate") (evidence E14) (turn 17))
    (claim (says "the money would be sent to Save the Children the same day") (by persuader) (words "I think it would be sent the same day to Save the Children") (evidence E17) (turn 19))))
