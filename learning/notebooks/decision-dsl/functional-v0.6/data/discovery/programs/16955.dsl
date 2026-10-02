(decision donation-16955
  (uses discovered-v1)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "Would you be interested in donating to their cause?") (evidence E7) (turn 7))
    (event (asks-about person share-reaching-recipients) (words "How much of what I donate goes to the children?") (evidence E10) (turn 10))
    (event (answers persuader person share-reaching-recipients) (words "About 86.5%, the rest goes to staff and other infastructure.") (evidence E11) (turn 11))
    (event (asks-about person paid-staff) (words "That's not a bad percentage considering, but isn't non-profit supposed to be volunteers?") (evidence E12) (turn 12))
    (event (answers persuader person paid-staff) (words "No, non-profits can have paid employees, and many charities when they reach a certain size need them to organize things.") (evidence E13) (turn 13))
    (event (answered-satisfactorily person paid-staff) (words "That's interesting to learn.") (evidence E14) (turn 14))
    (event (asks-about person use-of-funds) (words "What is the funding for the children used for primarily?") (evidence E15) (turn 14))
    (event (answers persuader person use-of-funds) (words "Save the Children also provides assistance to children that go through natural disasters or conflicts, along with protection from abuse, and access to healthcare.") (evidence E16) (turn 15))
    (event (asks-for persuader donate-a-little) (words "However, would you be willing to donate, even if it's just a small amount?") (evidence E21) (turn 19) (hypothesis "the words may instead be read as (asks-for-some persuader helping-children-abroad)") (alternative (asks-for-some persuader helping-children-abroad))))
  (states
    (state (knows-little-about person helping-children-abroad) (words "no I have not") (evidence E4) (turn 4)))
  (beliefs
    (belief (says-covered person helping-children) (words "I donate to children charity right here in the United States already") (evidence E8) (turn 8) (hypothesis "'already' may only report the gift, not say that it covers children's charity"))
    (belief (believes-neglected person child-protection-and-disaster-relief) (words "People don't usually think about protection from abuse and natural disaster relief.") (evidence E18) (turn 16))
    (belief (expects-growing-need person helping-children) (words "That's true and it seems like we're only going to continue seeing more need for a children's charity such as this world wide.") (evidence E20) (turn 18)))
  (statements
    (choice donate-all (words "I'll donate $2 for the children and feel like it's in safe hands of people willing and able to help them.") (evidence E22) (turn 20))
    (reason (for E22) (believes-effective person donate-all) (words "I'll donate $2 for the children and feel like it's in safe hands of people willing and able to help them.") (evidence E22) (turn 20))
    (judgment (approves person helping-children-abroad) (words "Well the name makes sense and sounds like a good cause.") (evidence E6) (turn 6))
    (judgment (approves person helping-children-abroad) (words "That's not a bad percentage considering, but isn't non-profit supposed to be volunteers?") (evidence E12) (turn 12))
    (judgment (approves person helping-children-abroad) (words "I like that!") (evidence E17) (turn 16))
    (judgment (approves person helping-children-abroad) (words "I'll donate $2 for the children and feel like it's in safe hands of people willing and able to help them.") (evidence E22) (turn 20))
    (claim (contributes-regularly person helping-children) (words "I donate to children charity right here in the United States already") (evidence E8) (turn 8))))
