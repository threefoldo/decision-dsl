(decision donation-20323
  (uses discovered-v1)
  (events
    (event (answers person persuader helping-children-abroad) (words "This specific charity works on children's issues in 120 countries, their main focus is on health and hunger.") (evidence E5) (turn 10))
    (event (has-given-to person helping-children) (words "Yes i do, I've donated on HITs, part or all of my reward.") (evidence E6) (turn 12)))
  (states
    (state (moved-by-need person helping-children) (words "I have a soft heart for children") (evidence E7) (turn 12))
    (state (moved-by-need persuader helping-children) (words "Me also a soft heart, I will definitely donate for future.") (evidence E8) (turn 13)))
  (preferences
    (preference (interested-in persuader helping-children) (words "Yes, I was interested in donating.") (evidence E2) (turn 5))
    (preference (interested-in persuader helping-children) (words "I will definitely be interested in donating.") (evidence E10) (turn 15)))
  (habits
    (habit (seldom-gives persuader charity) (words "But i do not donate any charities.") (evidence E3) (turn 7))
    (habit (contributes-regularly person helping-children) (words "Yes i do, I've donated on HITs, part or all of my reward.") (evidence E6) (turn 12) (hypothesis "'Yes i do' answers 'Do you donate any children's charities?'; said while persuading the other (manager, 20323), it may overstate")))
  (relations
    (relation (related-to person helping-children-abroad knows-of) (words "I have know few charities through MTurk, like 'Save the Children'") (evidence E4) (turn 8)))
  (actions
    (action (does person asks-other-to-give) (words "are you interested in donating?") (evidence E1) (turn 4)))
  (statements
    (choice (one-of donate-all donate-a-little) (by persuader) (words "Me also a soft heart, I will definitely donate for future.") (evidence E8) (turn 13))
    (judgment (approves person helping-children-abroad) (words "This organization is very transparent with its financial reports which made me trust them") (evidence E9) (turn 14))
    (judgment (approves person helping-children-abroad) (words "yes, they also work with big companies like IKEA and Disney, It is good to see some ethical companies") (evidence E11) (turn 16))))
