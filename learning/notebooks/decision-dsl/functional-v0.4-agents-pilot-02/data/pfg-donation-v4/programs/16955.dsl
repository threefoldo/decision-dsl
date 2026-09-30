(decision donation-16955
  (uses pfg-donation-v4)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-for-some persuader helping-children-abroad) (words "Would you be interested in donating to their cause?") (evidence E7) (turn 7))
    (fact (contributes-regularly person helping-children) (words "I donate to children charity right here in the United States already") (evidence E8) (turn 8))
    (fact (says-covered person helping-children) (words "I donate to children charity right here in the United States already") (evidence E8) (turn 8) (hypothesis "the words only report that they already give; they do not say that this giving covers the need (step 3 F2 hypothesis)"))
    (fact (asks-about person share-reaching-children) (words "How much of what I donate goes to the children?") (evidence E10) (turn 10))
    (fact (believes-effective person donate-all) (words "That's not a bad percentage considering, but isn't non-profit supposed to be volunteers?") (evidence E12) (turn 12))
    (fact (believes-effective person donate-a-little) (words "That's not a bad percentage considering, but isn't non-profit supposed to be volunteers?") (evidence E12) (turn 12))
    (fact (asks-about person paid-staff) (words "That's not a bad percentage considering, but isn't non-profit supposed to be volunteers?") (evidence E12) (turn 12))
    (fact (asks-about person use-of-funds) (words "What is the funding for the children used for primarily?") (evidence E15) (turn 14))
    (fact (moved-by-need person helping-children) (words "That's true and it seems like we're only going to continue seeing more need for a children's charity such as this world wide.") (evidence E20) (turn 18) (hypothesis "a remark about the world's future need, not a feeling that moves them"))
    (fact (asks-for-some persuader helping-children-abroad) (words "However, would you be willing to donate, even if it's just a small amount?") (evidence E21) (turn 19))
    (fact (believes-effective person donate-all) (words "I'll donate $2 for the children and feel like it's in safe hands of people willing and able to help them.") (evidence E22) (turn 20)))
  (targets
    (target donate-all (words "I'll donate $2 for the children and feel like it's in safe hands of people willing and able to help them.") (evidence E22) (turn 20)))
  (statements
    (approval (approves person helping-children-abroad) (words "Well the name makes sense and sounds like a good cause.") (evidence E6))
    (approval (approves person helping-children-abroad) (words "I like that!") (evidence E17)))
  (answer-with most-specific-chain))
