(decision donation-12502
  (uses pfg-donation-v2)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-about person helping-children-abroad) (words "and where does the money go if i do donate ? Straight to the organization ?") (evidence E5))
    (fact (moved-by-need person helping-children-abroad) (words "Oh man i was not aware of this") (evidence E11))
    (fact (asks-for-some persuader helping-children-abroad) (words "I hope you make a really good donation as the donations will go to a trusted fund where it will help many children.") (evidence E14)))
  (targets
    (target (one-of donate-all donate-a-little) (words "i sure will") (evidence E15) (turn 20)))
  (statements
    (approval (approves person helping-children-abroad) (words "that is just wonderful, i love hearing stories like this") (evidence E10)))
  (answer-with most-specific-chain))
