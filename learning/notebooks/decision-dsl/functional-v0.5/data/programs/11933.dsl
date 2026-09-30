(decision donation-11933
  (uses pfg-donation-v4)
  (events
    (event (has-given-to person charity) (words "I also like to make donations to causes that are important to me.") (evidence E3) (turn 4))
    (event (asks-about person helping-children-abroad) (words "I might have, can you give me a little more information about their purpose?") (evidence E6) (turn 8))
    (event (asks-for-some persuader helping-children-abroad) (words "How much would you like to donate?") (evidence E18) (turn 19)))
  (beliefs
    (belief (believes-effective person donate-all) (words "i agree, its very important that 100% of my donation goes towards the cause") (evidence E12) (turn 14))
    (belief (believes-effective person donate-a-little) (words "i agree, its very important that 100% of my donation goes towards the cause") (evidence E12) (turn 14)))
  (preferences
    (preference (values person helping-children) (words "that is a great cause and i love to help out charities that promote children's rights") (evidence E8) (turn 10))
    (preference (interested-in person helping-children) (words "I know I would") (evidence E10) (turn 12))
    (preference (moved-by-need person helping-children) (words "it so sad to hear about kids who can't get basic nutrition") (evidence E14) (turn 16))
    (preference (interested-in person helping-children) (words "I want to be part of the answer.") (evidence E17) (turn 18))
    (preference (interested-in person helping-children) (words "Yup, that's why I am so willing do make a donation.") (evidence E16) (turn 18)))
  (habits
    (habit (contributes-regularly person helping-children) (words "I donate regularly to the make-a-wish foundation") (evidence E4) (turn 6) (hypothesis "the giving elsewhere has no bearing on this request (step 3 marks it a hypothesis); Make-A-Wish is read as helping children")))
  (statements
    (choice (one-of donate-all donate-a-little) (words "I'm going to keep the amount I'm going to donate to myself.") (evidence E19) (turn 20))
    (approval (approves person helping-children-abroad) (words "that is a great cause and i love to help out charities that promote children's rights") (evidence E8) (turn 10))))
