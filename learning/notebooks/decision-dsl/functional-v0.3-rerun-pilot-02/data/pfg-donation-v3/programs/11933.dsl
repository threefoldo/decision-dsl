(decision donation-11933
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (contributes-regularly person helping-children) (words "I donate regularly to the make-a-wish foundation") (evidence E3) (turn 6))
    (fact (values person helping-children) (words "that is a great cause and i love to help out charities that promote children's rights") (evidence E6) (turn 10))
    (fact (asks-about person helping-children-abroad) (words "I might have, can you give me a little more information about their purpose?") (evidence E4) (turn 8))
    (fact (believes-effective person donate-all) (words "i agree, its very important that 100% of my donation goes towards the cause") (evidence E9) (turn 14) (hypothesis "reads 'i agree, 100% must go to the cause' as a requirement the persuader's assurance (E8) met; it may be only agreement with the persuader that never acted as a check"))
    (fact (believes-effective person donate-a-little) (words "i agree, its very important that 100% of my donation goes towards the cause") (evidence E9) (turn 14) (hypothesis "same reading as for donate-all: the full-delivery requirement taken as met by E8, or only agreement"))
    (fact (moved-by-need person helping-children-abroad) (words "it so sad to hear about kids who can't get basic nutrition") (evidence E11) (turn 16))
    (fact (asks-for-some persuader helping-children-abroad) (words "So let's remember that we are not here just to be sad about it but to be part of the solution.") (evidence E12) (turn 17))
    (fact (asks-for-some persuader helping-children-abroad) (words "How much would you like to donate?") (evidence E14) (turn 19)))
  (targets
    (target (one-of donate-all donate-a-little) (words "Yup, that's why I am so willing do make a donation.  I want to be part of the answer.") (evidence E13) (turn 18))
    (target (one-of donate-all donate-a-little) (words "I'm going to keep the amount I'm going to donate to myself.") (evidence E15) (turn 20)))
  (statements
    (approval (approves person helping-children-abroad) (words "that is a great cause and i love to help out charities that promote children's rights") (evidence E6)))
  (answer-with most-specific-chain))
