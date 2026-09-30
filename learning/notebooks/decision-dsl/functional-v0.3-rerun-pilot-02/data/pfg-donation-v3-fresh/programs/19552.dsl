(decision donation-19552
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-about person childrens-charity) (words "then u know children's charity?") (evidence E2) (turn 6))
    (fact (asks-about person persuader-giving) (words "do you donate any charity?") (evidence E3) (turn 8))
    (fact (gave-example persuader charity) (words "I donate more than 5. Do you donate any charity?") (evidence E4) (turn 11))
    (fact (has-given-to person charity) (words "yea! just for 5 are 8 times") (evidence E5) (turn 12))
    (fact (takes-task-as person getting-acquainted) (words "then are you married?") (evidence E7) (turn 16) (hypothesis "Asking about marriage may be only small talk, not a view of what the task is."))
    (fact (values person helping-children) (words "yes, i know. children's future life support the charity") (evidence E9) (turn 20) (hypothesis "The words are fragmentary: they may only say the person knows of children's charities, or approve of this one (then a statement)."))
    (fact (leaves-undecided person) (words "Persuader asks the persuadee to donate part of their $2 task payment to Save the Children; any amount from $0 to $2, deducted from the task payment. In this conversation the persuader never names Save the Children, never mentions the task payment, and never asks for a donation.") (evidence E1)))
  (targets
)
  (statements
)
  (answer-with most-specific-chain))
