(decision donation-4814
  (uses pfg-donation-v6)
  (events
    (event (asks-about person helping-children-abroad) (words "What do you know about the charity?") (evidence E3) (turn 2))
    (event (asks-about person charity-reputation) (words "What have you heard people say or have seen online about the charity?") (evidence E4) (turn 2))
    (event (asks-about person charity-rating) (words "Have you gone to a charity rating site to check on it?") (evidence E5) (turn 4))
    (event (asks-about person low-overhead) (words "I want to be assured that overhead costs are minimized.") (evidence E7) (turn 4))
    (event (names-amount person income-pledge-800) (words "I am willing to agree to 5 percent of my income for 6 months about 800 dollars.") (evidence E12) (turn 8))
    (event (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now? Your donation will be directly deducted from your task payment. You can choose any amount from $0 to all your payment.") (evidence E13) (turn 9))
    (event (asks-about person persuader-amount) (words "How much do you agree to?") (evidence E17) (turn 12))
    (event (offers-to-match persuader) (words "I will match your donation.") (evidence E18) (turn 13))
    (event (names-amount person income-pledge-1600) (words "o.k. let's say 1600 dollares total, o.k.?") (evidence E21) (turn 16))
    (event (names-amount person income-pledge-1800) (words "o.k. agreed 1800 dollares done") (evidence E22) (turn 18)))
  (preferences
    (preference (puts-first person direct-food-aid) (words "I'd prefer a secure food donation that directly transports to the areas the children live in instead of handing over to government officials.") (evidence E9) (turn 6) (hypothesis "a condition on giving, (requires person direct-food-aid), rather than a ranking"))
    (preference (puts-first person direct-food-aid) (words "I feel that using money to but food directly in their cities is best.") (evidence E10) (turn 6) (hypothesis "a view in general of the best use of aid money (a belief), with no bearing on this gift")))
  (statements
    (choice donate-a-little (words "I will donate 10 cents.") (evidence E14) (turn 10))
    (choice donate-a-little (words "o.k. 20 cents for now agreed and regular for 6 months, o.k.?") (evidence E19) (turn 14))
    (claim (says "as of Feb 2018 the charity was rated 97% transparent, 88% total") (by persuader) (words "As of Feb 2018 they were rated 97% transparant and an 88% total rating.") (evidence E8) (turn 5))
    (claim (says "Save the Children donations go straight to the needy") (by persuader) (words "Save the Children donations go straight to the needy.") (evidence E11) (turn 7))
    (claim (says "16.00s was agreed (matches neither 1600 nor 1800; left unresolved)") (by persuader) (words "16.00s was agreed.") (evidence E24) (turn 19))))
