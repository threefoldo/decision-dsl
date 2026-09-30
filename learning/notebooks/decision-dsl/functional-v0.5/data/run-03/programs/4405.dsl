(decision donation-4405
  (uses pfg-donation-v4)
  (events
    (event (asks-for persuader donate-a-little) (words "And for save the children I try and encourage everyone to make even a small donation to help children out.") (evidence E8) (turn 13) (hypothesis "the words may instead be read as (asks-for-some persuader helping-children-abroad)") (alternative (asks-for-some persuader helping-children-abroad)))
    (event (asks-for-some persuader helping-children-abroad) (words "How much would you donate?") (evidence E10) (turn 15)))
  (preferences
    (preference (interested-in person helping-children-abroad) (words "Yes, oh I would like to donate as well.") (evidence E9) (turn 14)))
  (statements
    (choice donate-a-little (by persuader) (words "i like to donate about 0.50 cents towards the organization") (evidence E7) (turn 11))
    (choice donate-a-little (words "I think I would also like to donate .50.") (evidence E11) (turn 16))
    (judgment (approves person helping-children-abroad) (words "Yes, I feel the exact same way too!") (evidence E5) (turn 10))
    (judgment (approves person helping-children-abroad) (words "I am very glad to hear this about the charity.") (evidence E18) (turn 20))))
