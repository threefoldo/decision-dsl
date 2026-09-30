(decision donation-14830
  (uses pfg-donation-v4)
  (events
    (event (asks-for persuader donate-a-little) (words "Today, you have a unique opportunity to donate part of your earnings from this HIT to an organization called Save The Children.") (evidence E5) (turn 5) (hypothesis "the words may instead be read as (asks-for-some persuader helping-children-abroad)") (alternative (asks-for-some persuader helping-children-abroad)))
    (event (gave-example family helping-children) (words "When I was a child, my family sponsored several children, I believe through that or a similar organization.") (evidence E6) (turn 6))
    (event (life-event person income-loss) (words "I have also experienced a significant loss of income, thus working on Mturk to make ends meet.") (evidence E13) (turn 14))
    (event (offers-to-match persuader) (words "I will DEFINITELY match you if you are willing to donate the 30 cents from your payment :)") (evidence E18) (turn 17))
    (event (asks-for persuader donate-a-little) (words "I will DEFINITELY match you if you are willing to donate the 30 cents from your payment :)") (evidence E18) (turn 17)))
  (states
    (state (moved-by-need person helping-children) (words "I understand that there are alot of children around the world in need.") (evidence E7) (turn 8) (hypothesis "an acknowledgement that many children are in need, not a statement of being moved"))
    (state (committed-elsewhere person money) (words "I help support my own grandchildren whose parents are having a lot of difficulty in the current economy.") (evidence E12) (turn 14))
    (state (needed-for task-pay essentials) (words "I have also experienced a significant loss of income, thus working on Mturk to make ends meet.") (evidence E13) (turn 14) (because (life-event person income-loss))))
  (statements
    (choice donate-a-little (words "Ok, well then I can certainly donate the 30 cents  as well.") (evidence E19) (turn 18))
    (reason (for E19) (offers-to-match persuader) (words "Ok, well then I can certainly donate the 30 cents  as well.") (evidence E19) (turn 18))
    (judgment (approves person helping-children-abroad) (words "That's a pretty good percentage, I think it's one of the highest for charitable organizations.") (evidence E9) (turn 10))))
