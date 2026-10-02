(decision donation-4814
  (uses discovered-v1)
  (events
    (event (asks-about person helping-children-abroad) (words "What do you know about the charity?") (evidence E3) (turn 2))
    (event (asks-about person helping-children-abroad) (words "What have you heard people say or have seen online about the charity?") (evidence E4) (turn 2))
    (event (asks-about person charity-rating) (words "Have you gone to a charity rating site to check on it?") (evidence E5) (turn 4))
    (event (answers persuader person charity-rating) (words "As of Feb 2018 they were rated 97% transparant and an 88% total rating.") (evidence E8) (turn 5))
    (event (answers persuader person direct-food-aid) (words "Save the Children donations go straight to the needy.") (evidence E11) (turn 7))
    (event (names-amount person usd-800-from-income) (words "I am willing to agree to 5 percent of my income for 6 months about 800 dollars.") (evidence E12) (turn 8))
    (event (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now? Your donation will be directly deducted from your task payment. You can choose any amount from $0 to all your payment.") (evidence E13) (turn 9))
    (event (asks-about person persuader-gift) (words "How much do you agree to?") (evidence E17) (turn 12))
    (event (offers-to-match persuader) (words "I will match your donation.") (evidence E18) (turn 13))
    (event (names-amount person usd-1600-from-income) (words "o.k. let's say 1600 dollares total, o.k.?") (evidence E21) (turn 16))
    (event (names-amount person usd-1800-from-income) (words "o.k. agreed 1800 dollares done") (evidence E22) (turn 18))
    (event (claims-amount persuader usd-16) (words "16.00s was agreed.") (evidence E24) (turn 19)))
  (states
    (state (feels-good-about person donate-a-little) (words "I feel good about this.") (evidence E16) (turn 12)))
  (preferences
    (preference (requires person low-overhead) (words "I want to be assured that overhead costs are minimized.") (evidence E7) (turn 4) (hypothesis "a wish for reassurance, met or dropped after the rating at turn 5; not a condition the gift lacks"))
    (preference (puts-first person direct-food-aid) (words "I'd prefer a secure food donation that directly transports to the areas the children live in instead of handing over to government officials.") (evidence E9) (turn 6))
    (preference (puts-first person direct-food-aid) (words "I feel that using money to but food directly in their cities is best.") (evidence E10) (turn 6) (hypothesis "a general view of how aid works best (a belief), not a ranking applied to this gift")))
  (actions
    (action (does person ends-conversation) (words "o.k. task done") (evidence E25) (turn 20)))
  (statements
    (choice donate-a-little (words "I will donate 10 cents.") (evidence E14) (turn 10))
    (choice donate-a-little (words "o.k. 20 cents for now agreed and regular for 6 months, o.k.?") (evidence E19) (turn 14))
    (claim (says-rated-well persuader helping-children-abroad) (by persuader) (words "As of Feb 2018 they were rated 97% transparant and an 88% total rating.") (evidence E8) (turn 5))
    (claim (says-reaches-recipient persuader helping-children-abroad) (by persuader) (words "Save the Children donations go straight to the needy.") (evidence E11) (turn 7))))
