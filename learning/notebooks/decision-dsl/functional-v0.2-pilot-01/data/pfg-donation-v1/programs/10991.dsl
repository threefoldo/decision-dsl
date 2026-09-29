(decision donation-10991
  (uses pfg-donation-v1)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (doubts-effect person donate-all) (words "its not because I dont believe in the cause. Its because I dont trust non profits") (evidence E10))
    (fact (doubts-effect person donate-a-little) (words "its not because I dont believe in the cause. Its because I dont trust non profits") (evidence E10))
    (fact (moved-by-need person helping-children-abroad) (words "I think that is is awful and sad.") (evidence E4))
    (fact (asks-for-some persuader helping-children-abroad) (words "Would you like to help and donate to them? Your donation will be directly deducted from your task payment. You can choose any amount from $0 to all your payment.") (evidence E2)))
  (targets
    (target give-nothing (words "I would like to donate $0") (evidence E9) (turn 16)))
  (statements
    (approval (approves person helping-children-abroad) (words "Oh nice thats sounds likes a good cause") (evidence E7))
    (approval (approves person helping-children-abroad) (words "That is awesome") (evidence E8)))
  (answer-with most-specific-chain))
