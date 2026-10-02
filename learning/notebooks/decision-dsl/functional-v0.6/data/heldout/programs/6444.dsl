(decision donation-6444
  (uses discovered-v1)
  (events
    (event (takes persuader donate-a-little) (words "I plan to donate $1 too.") (evidence E10) (turn 5)))
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "I was hoping I could interest you in donating a portion of your payment today toward it.") (evidence E2) (turn 3) (hypothesis "the words may instead be read as (asks-for persuader donate-a-little)") (alternative (asks-for persuader donate-a-little)))
    (event (describes persuader helping-children-abroad) (words "It's a charity that directly benefits kids in terms of education, food, etc., especially in war-torn countries.") (evidence E9) (turn 3))
    (event (asks-about person helping-children-abroad) (words "What are some recent successes the charity has had?") (evidence E3) (turn 6))
    (event (answers persuader person helping-children-abroad) (words "Right now, Save the Children is working with Rohingya Refugees and Hurricane Harvey victims among other things") (evidence E11) (turn 13)))
  (statements
    (choice donate-a-little (words "I could donate $1.") (evidence E4) (turn 4))
    (choice donate-a-little (by persuader) (words "I plan to donate $1 too.") (evidence E10) (turn 5))
    (judgment (approves person helping-children-abroad) (words "It's good to hear about things being done about the Rohingya situation.") (evidence E5) (turn 14))))
