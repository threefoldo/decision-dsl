(decision donation-4405
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (interested-in person helping-children-abroad) (words "Yes, oh I would like to donate as well.") (evidence E8) (turn 14))
    (fact (takes persuader donate-a-little) (words "i like to donate about 0.50 cents towards the organization") (evidence E5) (turn 11))
    (fact (same-situation persuader person) (words "I would donate around 0.50 cents. How much would you donate?") (evidence E9) (turn 15) (hypothesis "the persuader is another worker with the same $2 payment; other reading: the persuader's situation is not the persuadee's"))
    (fact (asks-for-some persuader helping-children-abroad) (words "I would donate around 0.50 cents. How much would you donate?") (evidence E9) (turn 15))
    (fact (asks-for persuader donate-a-little) (words "And for save the children I try and encourage everyone to make even a small donation to help children out.") (evidence E7) (turn 13))
    (fact (worries-too-little person donate-a-little) (words "Is that going to be enough?") (evidence E11) (turn 16))
    (fact (small-is-enough person helping-children-abroad) (words "Oh great I am glad to be helping out it makes me so happy.") (evidence E13) (turn 18) (hypothesis "'Oh great' adopts the partner's 'that is adequate'; other reading: it only acknowledges the reply"))
    (fact (values person helping-children-abroad) (words "Oh great I am glad to be helping out it makes me so happy.") (evidence E13) (turn 18))
    (fact (asks-about person when-money-is-sent) (words "Do you think the money will get sent right aay?") (evidence E14) (turn 18))
    (fact (believes-effective person donate-a-little) (words "I am very glad to hear this about the charity.") (evidence E16) (turn 20))
    (fact (believes-effective person donate-all) (words "I am very glad to hear this about the charity.") (evidence E16) (turn 20)))
  (targets
    (target donate-a-little (words "I think I would also like to donate .50.") (evidence E10) (turn 16)))
  (statements
    (approval (approves person helping-children-abroad) (words "Yes, I feel the exact same way too! I am glad we are on the same page.") (evidence E4)))
  (answer-with most-specific-chain))
