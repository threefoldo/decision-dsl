(decision donation-16955
  (uses pfg-donation-v5)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "Would you be interested in donating to their cause?") (evidence E7) (turn 7))
    (event (asks-about person share-to-children) (words "How much of what I donate goes to the children?") (evidence E10) (turn 10))
    (event (asks-about person paid-staff) (words "That's not a bad percentage considering, but isn't non-profit supposed to be volunteers?") (evidence E12) (turn 12))
    (event (asks-about person use-of-funds) (words "What is the funding for the children used for primarily?") (evidence E15) (turn 14))
    (event (asks-for persuader donate-a-little) (words "However, would you be willing to donate, even if it's just a small amount?") (evidence E21) (turn 19)))
  (beliefs
    (belief (believes-effective person donate-all) (words "That's not a bad percentage considering, but isn't non-profit supposed to be volunteers?") (evidence E12) (turn 12) (hypothesis "a mild judgment of the overhead share ('not a bad percentage'), not a belief that a gift achieves its aim"))
    (belief (believes-effective person donate-a-little) (words "That's not a bad percentage considering, but isn't non-profit supposed to be volunteers?") (evidence E12) (turn 12) (hypothesis "a mild judgment of the overhead share ('not a bad percentage'), not a belief that a gift achieves its aim"))
    (belief (believes-effective person donate-all) (words "I'll donate $2 for the children and feel like it's in safe hands of people willing and able to help them.") (evidence E22) (turn 20))
    (belief (believes-effective person donate-a-little) (words "I'll donate $2 for the children and feel like it's in safe hands of people willing and able to help them.") (evidence E22) (turn 20)))
  (preferences
    (preference (moved-by-need person helping-children) (words "That's true and it seems like we're only going to continue seeing more need for a children's charity such as this world wide.") (evidence E20) (turn 18) (hypothesis "a prediction that need will grow, not being moved by it")))
  (habits
    (habit (contributes-regularly person helping-children) (words "I donate to children charity right here in the United States already") (evidence E8) (turn 8)))
  (statements
    (choice donate-all (words "I'll donate $2 for the children and feel like it's in safe hands of people willing and able to help them.") (evidence E22) (turn 20))
    (approval (approves person helping-children-abroad) (words "Well the name makes sense and sounds like a good cause.") (evidence E6) (turn 6))
    (approval (approves person helping-children-abroad) (words "I like that!") (evidence E17) (turn 16))))
