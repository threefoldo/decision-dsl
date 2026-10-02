(decision donation-14830
  (uses discovered-v1)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "Today, you have a unique opportunity to donate part of your earnings from this HIT to an organization called Save The Children.") (evidence E5) (turn 5))
    (event (gave-example family helping-children) (words "When I was a child, my family sponsored several children, I believe through that or a similar organization.") (evidence E6) (turn 6))
    (event (life-event person income-loss) (words "I have also experienced a significant loss of income, thus working on Mturk to make ends meet.") (evidence E13) (turn 14))
    (event (asks-about person match) (words "will you be able to match that amount?") (evidence E16) (turn 16))
    (event (offers-to-match persuader) (words "I will DEFINITELY match you if you are willing to donate the 30 cents from your payment :)") (evidence E18) (turn 17))
    (event (asks-for persuader donate-a-little) (words "I will DEFINITELY match you if you are willing to donate the 30 cents from your payment :)") (evidence E18) (turn 17)))
  (states
    (state (moved-by-need person helping-children-abroad) (words "I understand that there are alot of children around the world in need.") (evidence E7) (turn 8) (hypothesis "'I understand that there are alot of children ... in need' states awareness of the need, not being moved by it"))
    (state (committed-elsewhere person money) (words "I help support my own grandchildren whose parents are having a lot of difficulty in the current economy.") (evidence E12) (turn 14) (hypothesis "'help support my own grandchildren' may be care rather than money"))
    (state (means-limited person money) (words "I have also experienced a significant loss of income, thus working on Mturk to make ends meet.") (evidence E13) (turn 14) (because (life-event person income-loss)))
    (state (feels-good-about person donate-a-little) (words "Good way to end my night.") (evidence E20) (turn 18)))
  (beliefs
    (belief (believes-payment-is person 0.30) (words "Ok, well then I can certainly donate the 30 cents  as well.") (evidence E19) (turn 18) (hypothesis "'the 30 cents' shows they take the persuader's figure as their payment; they do not say so")))
  (preferences
    (preference (considers person donate-a-little) (words "Well, I think I could probably send at least 50 cents") (evidence E15) (turn 16)))
  (habits
    (habit (seldom-gives person charity) (words "No, I don't") (evidence E4) (turn 4)))
  (relations
    (relation (related-to person grandchildren supports) (words "I help support my own grandchildren whose parents are having a lot of difficulty in the current economy.") (evidence E12) (turn 14)))
  (statements
    (choice donate-a-little (words "Ok, well then I can certainly donate the 30 cents  as well.") (evidence E19) (turn 18))
    (reason (for E19) (offers-to-match persuader) (words "Ok, well then I can certainly donate the 30 cents  as well.") (evidence E19) (turn 18))
    (reason (for E19) (believes-payment-is person 0.30) (words "Ok, well then I can certainly donate the 30 cents  as well.") (evidence E19) (turn 18))
    (judgment (approves person helping-children-abroad) (words "That's a pretty good percentage, I think it's one of the highest for charitable organizations.") (evidence E9) (turn 10))
    (claim (states-payment persuader 0.30) (by persuader) (words "The payment for this HIT is 30 cents (at least on my end) and I don't think we can exceed that amount.") (evidence E17) (turn 17))))
