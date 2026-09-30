(decision donation-16955
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (contributes-regularly person helping-children) (words "I donate to children charity right here in the United States already") (evidence E4) (turn 8))
    (fact (asks-about person share-reaching-children) (words "How much of what I donate goes to the children?") (evidence E6) (turn 10))
    (fact (believes-effective person donate-all) (words "That's not a bad percentage considering, but isn't non-profit supposed to be volunteers?") (evidence E8) (turn 12))
    (fact (believes-effective person donate-a-little) (words "That's not a bad percentage considering, but isn't non-profit supposed to be volunteers?") (evidence E8) (turn 12))
    (fact (asks-about person paid-staff) (words "That's not a bad percentage considering, but isn't non-profit supposed to be volunteers?") (evidence E8) (turn 12))
    (fact (asks-about person uses-of-funds) (words "That's interesting to learn. What is the funding for the children used for primarily? Housing, food, or schooling?") (evidence E10) (turn 14))
    (fact (values person helping-children) (words "I like that! People don't usually think about protection from abuse and natural disaster relief.") (evidence E12) (turn 16))
    (fact (moved-by-need person helping-children) (words "That's true and it seems like we're only going to continue seeing more need for a children's charity such as this world wide.") (evidence E14) (turn 18) (hypothesis "The words predict growing need for such a charity; that the person is moved by it is a reading, and it may be only a remark agreeing with the persuader."))
    (fact (asks-for-some persuader helping-children-abroad) (words "would you be willing to donate, even if it's just a small amount?") (evidence E15) (turn 19))
    (fact (believes-effective person donate-all) (words "I'll donate $2 for the children and feel like it's in safe hands of people willing and able to help them.") (evidence E16) (turn 20)))
  (targets
    (target donate-all (words "I'll donate $2 for the children and feel like it's in safe hands of people willing and able to help them.") (evidence E16) (turn 20)))
  (statements
    (approval (approves person helping-children-abroad) (words "Well the name makes sense and sounds like a good cause.") (evidence E3)))
  (answer-with most-specific-chain))
