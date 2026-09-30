(decision donation-16955
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (contributes-regularly person helping-children) (words "I donate to children charity right here in the United States already") (evidence E4) (turn 8))
    (fact (asks-about person overhead) (words "How much of what I donate goes to the children?") (evidence E6) (turn 10))
    (fact (believes-effective person donate-all) (words "That's not a bad percentage considering, but isn't non-profit supposed to be volunteers?") (evidence E8) (turn 12) (hypothesis "'not a bad percentage considering' may only accept the overhead rather than affirm that the gift works; the volunteer doubt in the same sentence was answered and not raised again"))
    (fact (believes-effective person donate-a-little) (words "That's not a bad percentage considering, but isn't non-profit supposed to be volunteers?") (evidence E8) (turn 12) (hypothesis "as for donate-all: the words cover any gift to the charity"))
    (fact (asks-about person uses-of-funds) (words "That's interesting to learn. What is the funding for the children used for primarily? Housing, food, or schooling?") (evidence E10) (turn 14))
    (fact (values person helping-children-abroad) (words "I like that! People don't usually think about protection from abuse and natural disaster relief.") (evidence E12) (turn 16))
    (fact (moved-by-need person helping-children-abroad) (words "That's true and it seems like we're only going to continue seeing more need for a children's charity such as this world wide.") (evidence E14) (turn 18) (hypothesis "the words state an expectation that need will grow worldwide, a belief; reading it as being moved by that need is as plausible as reading it as a remark"))
    (fact (believes-effective person donate-all) (words "I'll donate $2 for the children and feel like it's in safe hands of people willing and able to help them.") (evidence E16) (turn 20)))
  (targets
    (target donate-all (words "I'll donate $2") (evidence E17) (turn 20)))
  (statements
    (approval (approves person helping-children-abroad) (words "Well the name makes sense and sounds like a good cause.") (evidence E3)))
  (answer-with most-specific-chain))
