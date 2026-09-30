(decision donation-4814
  (uses pfg-donation-v5)
  (events
    (event (asks-about person helping-children-abroad) (words "What do you know about the charity?") (evidence E3) (turn 2))
    (event (asks-about person helping-children-abroad) (words "What have you heard people say or have seen online about the charity?") (evidence E4) (turn 2))
    (event (asks-about person charity-rating) (words "Have you gone to a charity rating site to check on it?") (evidence E5) (turn 4))
    (event (asks-about person overhead) (words "I want to be assured that overhead costs are minimized.") (evidence E7) (turn 4))
    (event (names-amount person pledge-800-usd) (words "I am willing to agree to 5 percent of my income for 6 months about 800 dollars.") (evidence E12) (turn 8))
    (event (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now? Your donation will be directly deducted from your task payment. You can choose any amount from $0 to all your payment.") (evidence E13) (turn 9))
    (event (asks-about person persuader-gift) (words "How much do you agree to?") (evidence E17) (turn 12))
    (event (offers-to-match persuader) (words "I will match your donation.") (evidence E18) (turn 13))
    (event (names-amount person pledge-1600-usd) (words "o.k. let's say 1600 dollares total, o.k.?") (evidence E21) (turn 16))
    (event (names-amount person pledge-1800-usd) (words "o.k. agreed 1800 dollares done") (evidence E22) (turn 18)))
  (preferences
    (preference (puts-first person direct-food-aid) (words "I'd prefer a secure food donation that directly transports to the areas the children live in instead of handing over to government officials.") (evidence E9) (turn 6))
    (preference (puts-first person direct-food-aid) (words "I feel that using money to but food directly in their cities is best.") (evidence E10) (turn 6)))
  (statements
    (choice donate-a-little (words "I will donate 10 cents.") (evidence E14) (turn 10))
    (choice donate-a-little (words "o.k. 20 cents for now agreed and regular for 6 months, o.k.?") (evidence E19) (turn 14))
    (approval (approves person donate-a-little) (words "I feel good about this.") (evidence E16) (turn 12))))
