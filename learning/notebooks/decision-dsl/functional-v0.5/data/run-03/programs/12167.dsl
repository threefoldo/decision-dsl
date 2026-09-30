(decision donation-12167
  (uses pfg-donation-v4)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "i'm supposed to get you to donate to the charity") (evidence E6) (turn 11))
    (event (asks-for-some persuader helping-children-abroad) (words "i think any amount you want?") (evidence E13) (turn 19))
    (event (asks-for persuader donate-a-little) (words "like a buck or something is usual for hits on mturk") (evidence E14) (turn 19)))
  (statements
    (choice donate-a-little (words "but lets just say 1 dollar to be safe") (evidence E16) (turn 20))
    (choice donate-a-little (words "1 dollar it is!") (evidence E20) (turn 22))
    (judgment (approves person helping-children-abroad) (words "I mean why wouldn't I donate to save the children?") (evidence E9) (turn 14))))
