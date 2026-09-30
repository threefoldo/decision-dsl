(decision donation-4814
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-about person charity-reputation) (words "What do you know about the charity? What have you heard people say or have seen online about the charity?") (evidence E2) (turn 2))
    (fact (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now? Your donation will be directly deducted from your task payment.") (evidence E9) (turn 9))
    (fact (names-amount person five-percent-of-income-for-six-months) (words "I am willing to agree to 5 percent of my income for 6 months about 800 dollars.") (evidence E8) (turn 8))
    (fact (names-amount person 1600-dollars) (words "o.k. let's say 1600 dollares total, o.k.?") (evidence E15) (turn 16))
    (fact (names-amount person 1800-dollars) (words "o.k. agreed 1800 dollares done") (evidence E16) (turn 18))
    (fact (names-amount persuader 16-dollars) (words "16.00s was agreed. Thank you for participating!") (evidence E17) (turn 19))
    (fact (values person helping-children-abroad) (words "I feel good about this.") (evidence E11) (turn 12))
    (fact (asks-about person partner-amount) (words "How much do you agree to?") (evidence E12) (turn 12))
    (fact (offers-to-match persuader) (words "I will match your donation.") (evidence E13) (turn 13)))
  (targets
    (target donate-a-little (words "I will donate 10 cents.") (evidence E10) (turn 10))
    (target donate-a-little (words "o.k. 20 cents for now agreed and regular for 6 months, o.k.?") (evidence E14) (turn 14)))
  (statements
)
  (answer-with most-specific-chain))
