(decision donation-3569
  (uses pfg-donation-v1)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (needed-for task-pay essentials) (words "To live my life and pay my rent. It is very pressing") (evidence E14))
    (fact (keeps person task-pay) (words "No, I think I will be keeping my money, sorry.") (evidence E5) (hypothesis "At turn 20 the person accepts $0.01, so the wish to keep all of the pay may hold only against larger amounts, not at the end."))
    (fact (moved-by-need person helping-children) (words "That is very unfortunate. I hope that their suffering stops.") (evidence E7))
    (fact (asks-about person persuader-gift) (words "Did you donate? How much have you donated?") (evidence E16))
    (fact (gave-example persuader helping-children) (words "im donating 0.10") (evidence E17))
    (fact (asks-for persuader donate-a-little) (words "all im asking you to donate is 0.01 thats very low") (evidence E19)))
  (targets
    (target donate-a-little (words "I think maybe I can do that. $0.01 sounds nice.") (evidence E20) (turn 20)))
  (statements
)
  (answer-with most-specific-chain))
