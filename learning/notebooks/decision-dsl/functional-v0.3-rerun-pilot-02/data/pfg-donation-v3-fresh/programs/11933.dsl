(decision donation-11933
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (contributes-regularly person helping-children) (words "I donate regularly to the make-a-wish foundation") (evidence E3) (turn 6))
    (fact (values person helping-children-abroad) (words "that is a great cause and i love to help out charities that promote children's rights") (evidence E6) (turn 10))
    (fact (asks-about person helping-children-abroad) (words "I might have, can you give me a little more information about their purpose?") (evidence E4) (turn 8))
    (fact (believes-effective person donate-all) (words "i agree, its very important that 100% of my donation goes towards the cause") (evidence E9) (turn 14) (hypothesis "the condition that 100% reaches the cause is met by the persuader's assurance just before; it may instead be only agreement with the persuader and never a check"))
    (fact (believes-effective person donate-a-little) (words "i agree, its very important that 100% of my donation goes towards the cause") (evidence E9) (turn 14) (hypothesis "as for donate-all: the requirement met by the assurance, or only agreement"))
    (fact (moved-by-need person helping-children-abroad) (words "it so sad to hear about kids who can't get basic nutrition") (evidence E11) (turn 16))
    (fact (interested-in person helping-children-abroad) (words "would you like to donate to save the children?  I know I would") (evidence E7) (turn 12))
    (fact (asks-for-some persuader helping-children-abroad) (words "How much would you like to donate?") (evidence E14) (turn 19)))
  (targets
    (target (one-of donate-all donate-a-little) (words "Yup, that's why I am so willing do make a donation.  I want to be part of the answer.") (evidence E13) (turn 18))
    (target (one-of donate-all donate-a-little) (words "I'm going to keep the amount I'm going to donate to myself.") (evidence E15) (turn 20)))
  (statements
    (approval (approves person helping-children-abroad) (words "that is a great cause and i love to help out charities that promote children's rights") (evidence E6)))
  (answer-with most-specific-chain))
