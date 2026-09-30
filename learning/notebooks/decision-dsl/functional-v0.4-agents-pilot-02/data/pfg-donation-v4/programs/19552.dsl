(decision donation-19552
  (uses pfg-donation-v4)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-about person helping-children) (words "then u know children's charity?") (evidence E4) (turn 6))
    (fact (asks-about person persuader-giving) (words "do you donate any charity?") (evidence E5) (turn 8))
    (fact (has-given-to person charity) (words "yea! just for 5 are 8 times") (evidence E7) (turn 12))
    (fact (has-given-to person charity) (words "dottaly $500 dollar..") (evidence E9) (turn 14))
    (fact (values person helping-children) (words "children's future life support the charity") (evidence E13) (turn 20) (hypothesis "the charity supports children's future (a remark about the charity), not their own support for it")))
  (targets
)
  (statements
)
  (answer-with most-specific-chain))
