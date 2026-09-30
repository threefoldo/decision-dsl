(decision donation-14830
  (uses pfg-donation-v6)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "Today, you have a unique opportunity to donate part of your earnings from this HIT to an organization called Save The Children.") (evidence E5) (turn 5) (hypothesis "the words may instead be read as (asks-for persuader donate-a-little)") (alternative (asks-for persuader donate-a-little)))
    (event (gave-example family helping-children) (words "When I was a child, my family sponsored several children, I believe through that or a similar organization.") (evidence E6) (turn 6) (hypothesis "the words may instead be read as (gave-example family helping-children-abroad)") (alternative (gave-example family helping-children-abroad)))
    (event (life-event person income-loss) (words "I have also experienced a significant loss of income, thus working on Mturk to make ends meet.") (evidence E13) (turn 14))
    (event (asks-for-some persuader helping-children-abroad) (words "The donation you choose to commit (which can be as little as 1 cent) will be deducted from the payment for this HIT and automatically sent to save the children by the requestor.") (evidence E14) (turn 15) (hypothesis "the words may instead be read as (asks-for persuader donate-a-little)") (alternative (asks-for persuader donate-a-little)))
    (event (asks-about person match) (words "will you be able to match that amount?") (evidence E16) (turn 16))
    (event (offers-to-match persuader) (words "I will DEFINITELY match you if you are willing to donate the 30 cents from your payment :)") (evidence E18) (turn 17))
    (event (asks-for persuader donate-a-little) (words "I will DEFINITELY match you if you are willing to donate the 30 cents from your payment :)") (evidence E18) (turn 17)))
  (states
    (state (moved-by-need person helping-children) (words "I understand that there are alot of children around the world in need.") (evidence E7) (turn 8) (hypothesis "acknowledges the need without saying they are moved by it"))
    (state (committed-elsewhere person money) (words "I help support my own grandchildren whose parents are having a lot of difficulty in the current economy.") (evidence E12) (turn 14))
    (state (means-limited person money) (words "I have also experienced a significant loss of income, thus working on Mturk to make ends meet.") (evidence E13) (turn 14) (because (life-event person income-loss))))
  (preferences
    (preference (considers person donate-a-little) (words "Well, I think I could probably send at least 50 cents") (evidence E15) (turn 16)))
  (habits
    (habit (seldom-gives person charity) (words "No, I don't") (evidence E4) (turn 4) (hypothesis "not giving now may have no bearing on this request") (because (committed-elsewhere person money) (means-limited person money))))
  (statements
    (choice donate-a-little (words "Ok, well then I can certainly donate the 30 cents  as well.") (evidence E19) (turn 18))
    (reason (for E19) (says "the persuader says the payment is 30 cents and promises to match ('well then')") (words "Ok, well then I can certainly donate the 30 cents  as well.") (evidence E19) (turn 18))
    (judgment (approves person helping-children-abroad) (words "That's a pretty good percentage, I think it's one of the highest for charitable organizations.") (evidence E9) (turn 10))
    (claim (says "86% of donations go to programs, 14% to management and fundraising") (by persuader) (words "86% of their donations go directly toward program funding while the remaining 14% goes toward management efforts and fundraising.") (evidence E8) (turn 9))
    (claim (says "the payment for this HIT is 30 cents and the gift cannot exceed it") (by persuader) (words "The payment for this HIT is 30 cents (at least on my end) and I don't think we can exceed that amount.") (evidence E17) (turn 17))))
