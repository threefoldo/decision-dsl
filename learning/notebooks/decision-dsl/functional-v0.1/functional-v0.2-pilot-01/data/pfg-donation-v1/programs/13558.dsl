(decision donation-13558
  (uses pfg-donation-v1)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (interested-in person helping-children-abroad) (words "Ok How can I help") (evidence E4))
    (fact (small-is-enough person helping-children-abroad) (words "Sure I do") (evidence E8))
    (fact (asks-for persuader donate-a-little) (words "So how much can I count on your donation to save the children now? 30 cents? 25?") (evidence E13))
    (fact (rejects person persuader) (words "No I do not.") (evidence E6)))
  (targets
    (target donate-a-little (words "50 cents for me") (evidence E14) (turn 20)))
  (statements
)
  (answer-with most-specific-chain))
