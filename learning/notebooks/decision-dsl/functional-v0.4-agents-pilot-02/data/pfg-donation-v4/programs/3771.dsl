(decision donation-3771
  (uses pfg-donation-v4)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-for-some persuader helping-children-abroad) (words "I was wondering if you would like to donate some of your payment(between $0 and $2) to them?") (evidence E3) (turn 17))
    (fact (interested-in person helping-children-abroad) (words "I sure would!") (evidence E5) (turn 18))
    (fact (asks-about person use-of-gift) (words "Do you know what part of the charity my donation would go to?") (evidence E7) (turn 18)))
  (targets
    (target donate-a-little (words "I will donate a dollar!") (evidence E10) (turn 20)))
  (statements
    (approval (approves person helping-children-abroad) (words "That sounds great!") (evidence E9)))
  (answer-with most-specific-chain))
