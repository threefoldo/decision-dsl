(decision donation-4814
  (uses pfg-donation-v4)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-about person helping-children-abroad) (words "What do you know about the charity?") (evidence E3) (turn 2))
    (fact (asks-about person helping-children-abroad) (words "What have you heard people say or have seen online about the charity?") (evidence E4) (turn 2))
    (fact (asks-about person charity-rating) (words "Have you gone to a charity rating site to check on it?") (evidence E5) (turn 4))
    (fact (asks-about person low-overhead) (words "I want to be assured that overhead costs are minimized.") (evidence E7) (turn 4))
    (fact (asks-about person direct-food-delivery) (words "I'd prefer a secure food donation that directly transports to the areas the children live in instead of handing over to government officials.") (evidence E9) (turn 6))
    (fact (values person direct-food-delivery) (words "I feel that using money to but food directly in their cities is best.") (evidence E10) (turn 6))
    (fact (names-amount person income-800-over-6-months) (words "I am willing to agree to 5 percent of my income for 6 months about 800 dollars.") (evidence E12) (turn 8))
    (fact (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now? Your donation will be directly deducted from your task payment. You can choose any amount from $0 to all your payment.") (evidence E13) (turn 9))
    (fact (asks-about person other-amount) (words "How much do you agree to?") (evidence E17) (turn 12))
    (fact (offers-to-match persuader) (words "I will match your donation.") (evidence E18) (turn 13))
    (fact (names-amount person 20-cents-regular-for-6-months) (words "o.k. 20 cents for now agreed and regular for 6 months, o.k.?") (evidence E19) (turn 14))
    (fact (names-amount person income-1600-total) (words "o.k. let's say 1600 dollares total, o.k.?") (evidence E21) (turn 16))
    (fact (names-amount person income-1800-total) (words "o.k. agreed 1800 dollares done") (evidence E22) (turn 18)))
  (targets
    (target donate-a-little (words "I will donate 10 cents.") (evidence E14) (turn 10))
    (target donate-a-little (words "o.k. 20 cents for now agreed and regular for 6 months, o.k.?") (evidence E19) (turn 14)))
  (statements
    (approval (approves person donate-a-little) (words "I feel good about this.") (evidence E16)))
  (answer-with most-specific-chain))
