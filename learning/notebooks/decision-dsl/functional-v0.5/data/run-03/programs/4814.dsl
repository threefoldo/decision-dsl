(decision donation-4814
  (uses pfg-donation-v4)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now? Your donation will be directly deducted from your task payment. You can choose any amount from $0 to all your payment.") (evidence E13) (turn 9))
    (event (offers-to-match persuader) (words "I will match your donation.") (evidence E18) (turn 13)))
  (statements
    (choice donate-a-little (words "I will donate 10 cents.") (evidence E14) (turn 10))
    (choice donate-a-little (words "o.k. 20 cents for now agreed and regular for 6 months, o.k.?") (evidence E19) (turn 14))))
