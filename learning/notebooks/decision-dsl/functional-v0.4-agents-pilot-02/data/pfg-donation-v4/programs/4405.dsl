(decision donation-4405
  (uses pfg-donation-v4)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (believes-effective person donate-all) (words "Yes, I feel the exact same way too!") (evidence E5) (turn 10))
    (fact (believes-effective person donate-a-little) (words "Yes, I feel the exact same way too!") (evidence E5) (turn 10))
    (fact (feels-duty person helping-children-abroad) (words "Yes, I feel the exact same way too!") (evidence E5) (turn 10))
    (fact (asks-about person other-amount) (words "How much would you like to donate?") (evidence E6) (turn 10))
    (fact (takes persuader donate-a-little) (words "i like to donate about 0.50 cents towards the organization") (evidence E7) (turn 11))
    (fact (asks-for-some persuader helping-children-abroad) (words "And for save the children I try and encourage everyone to make even a small donation to help children out.") (evidence E8) (turn 13))
    (fact (interested-in person helping-children-abroad) (words "Yes, oh I would like to donate as well.") (evidence E9) (turn 14))
    (fact (asks-for-some persuader helping-children-abroad) (words "How much would you donate?") (evidence E10) (turn 15))
    (fact (worries-too-little person donate-a-little) (words "Is that going to be enough?") (evidence E13) (turn 16))
    (fact (values person helping-children-abroad) (words "Oh great I am glad to be helping out it makes me so happy.") (evidence E15) (turn 18))
    (fact (asks-about person transfer-timing) (words "Do you think the money will get sent right aay?") (evidence E16) (turn 18)))
  (targets
    (target donate-a-little (words "I think I would also like to donate .50.") (evidence E11) (turn 16)))
  (statements
    (approval (approves person helping-children-abroad) (words "I am very glad to hear this about the charity.") (evidence E18)))
  (answer-with most-specific-chain))
