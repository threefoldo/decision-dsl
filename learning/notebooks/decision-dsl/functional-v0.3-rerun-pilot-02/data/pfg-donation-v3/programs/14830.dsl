(decision donation-14830
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (seldom-gives person charity) (words "No, I don't") (evidence E3) (turn 4))
    (fact (committed-elsewhere person money) (words "I help support my own grandchildren whose parents are having a lot of difficulty in the current economy. I have also experienced a significant loss of income, thus working on Mturk to make ends meet.") (evidence E8) (turn 14))
    (fact (means-limited person money) (words "I help support my own grandchildren whose parents are having a lot of difficulty in the current economy. I have also experienced a significant loss of income, thus working on Mturk to make ends meet.") (evidence E8) (turn 14))
    (fact (needed-for task-pay essentials) (words "I help support my own grandchildren whose parents are having a lot of difficulty in the current economy. I have also experienced a significant loss of income, thus working on Mturk to make ends meet.") (evidence E8) (turn 14))
    (fact (gave-example family helping-children-abroad) (words "When I was a child, my family sponsored several children, I believe through that or a similar organization.") (evidence E4) (turn 6))
    (fact (believes-effective person donate-all) (words "That's a pretty good percentage, I think it's one of the highest for charitable organizations.") (evidence E6) (turn 10))
    (fact (believes-effective person donate-a-little) (words "That's a pretty good percentage, I think it's one of the highest for charitable organizations.") (evidence E6) (turn 10))
    (fact (same-situation persuader person) (words "I understand needing MTurk for supplemental income as our family is single income right now and sometimes its rough living paycheck to paycheck!") (evidence E9) (turn 15))
    (fact (asks-for-some persuader helping-children-abroad) (words "The donation you choose to commit (which can be as little as 1 cent) will be deducted from the payment for this HIT and automatically sent to save the children by the requestor.") (evidence E10) (turn 15))
    (fact (asks-about person match) (words "Well, I think I could probably send at least 50 cents, will you be able to match that amount?") (evidence E11) (turn 16))
    (fact (offers-to-match persuader) (words "I will DEFINITELY match you if you are willing to donate the 30 cents from your payment :)") (evidence E12) (turn 17)))
  (targets
    (target donate-a-little (words "oh! Ok, well then I can certainly donate the 30 cents  as well. Good way to end my night.") (evidence E13) (turn 18)))
  (statements
    (approval (approves person helping-children-abroad) (words "That's a pretty good percentage, I think it's one of the highest for charitable organizations.") (evidence E6)))
  (answer-with most-specific-chain))
