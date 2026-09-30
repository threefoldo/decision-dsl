(decision donation-16955
  (uses pfg-donation-v4)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "Would you be interested in donating to their cause?") (evidence E7) (turn 7))
    (event (asks-for persuader donate-a-little) (words "However, would you be willing to donate, even if it's just a small amount?") (evidence E21) (turn 19) (hypothesis "the words may instead be read as (asks-for-some persuader helping-children-abroad)") (alternative (asks-for-some persuader helping-children-abroad))))
  (states
    (state (moved-by-need person helping-children) (words "That's true and it seems like we're only going to continue seeing more need for a children's charity such as this world wide.") (evidence E20) (turn 18) (hypothesis "a forecast about the world (more need to come), not a feeling of being moved")))
  (beliefs
    (belief (says-covered person helping-children) (words "I donate to children charity right here in the United States already") (evidence E8) (turn 8) (hypothesis "the words only report the existing gift, in answer to the ask, and do not say it covers the cause")))
  (statements
    (choice donate-all (words "I'll donate $2 for the children and feel like it's in safe hands of people willing and able to help them.") (evidence E22) (turn 20))
    (judgment (approves person helping-children-abroad) (words "Well the name makes sense and sounds like a good cause.") (evidence E6) (turn 6))
    (judgment (approves person helping-children-abroad) (words "That's not a bad percentage considering, but isn't non-profit supposed to be volunteers?") (evidence E12) (turn 12))
    (judgment (approves person helping-children-abroad) (words "I like that!") (evidence E17) (turn 16))
    (judgment (approves person helping-children-abroad) (words "I'll donate $2 for the children and feel like it's in safe hands of people willing and able to help them.") (evidence E22) (turn 20))
    (claim (contributes-regularly person helping-children) (words "I donate to children charity right here in the United States already") (evidence E8) (turn 8))))
