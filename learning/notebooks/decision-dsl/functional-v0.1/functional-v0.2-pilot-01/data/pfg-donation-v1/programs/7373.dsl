(decision donation-7373
  (uses pfg-donation-v1)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (interested-in person helping-children) (words "I would love to donate") (evidence E5))
    (fact (values person helping-children) (words "I want to make all those kids so happy") (evidence E11))
    (fact (believes-effective person donate-all) (words "I know its small amount but it really adds up man") (evidence E12))
    (fact (asks-about person more-information) (words "It sounds great, but tell me some more information.") (evidence E3))
    (fact (asks-for-some persuader helping-children) (words "Great!  Then donate away!") (evidence E7))
    (fact (asks-about person persuader-gift) (words "Have you donated to them?") (evidence E13))
    (fact (gave-example persuader helping-children) (words "I have several times over the course of my life.  It's a charity I believe in.") (evidence E14)))
  (targets
    (target donate-all (words "Think I will give the 2 dollars") (evidence E8) (turn 6))
    (target (one-of donate-all donate-a-little) (words "Yes I am ready to donate for sure!") (evidence E16) (turn 20)))
  (statements
    (approval (approves person helping-children-abroad) (words "That does sound like a good cause") (evidence E6)))
  (answer-with most-specific-chain))
