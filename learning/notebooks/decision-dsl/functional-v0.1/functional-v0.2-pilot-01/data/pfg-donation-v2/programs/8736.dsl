(decision donation-8736
  (uses pfg-donation-v2)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-about person what-the-charity-does) (words "What does save the children do? Does it help children in the States or in other countries?") (evidence E4))
    (fact (values person helping-children) (words "Children's rights are so important. They are so reliant on adults and need people looking out for them.") (evidence E14))
    (fact (contributes-regularly person helping-children) (words "I support a hospital in DC called Children's National Hospital.") (evidence E16) (hypothesis "Another reading: giving is spread across charities, which would make part of the person's money committed elsewhere rather than a reason to give."))
    (fact (asks-for-some persuader helping-children) (words "You can donate any amount up to all your payment for this task ($2.00)") (evidence E9)))
  (targets
    (target (one-of donate-all donate-a-little) (words "I would be happy to donate.") (evidence E8) (turn 8))
    (target donate-a-little (words "I think I will donate $1") (evidence E10) (turn 10)))
  (statements
    (approval (approves person helping-children-abroad) (words "That is wonderful!") (evidence E6)))
  (answer-with most-specific-chain))
