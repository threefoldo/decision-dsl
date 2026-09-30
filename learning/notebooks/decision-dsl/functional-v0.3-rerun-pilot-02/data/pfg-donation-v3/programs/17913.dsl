(decision donation-17913
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (contributes-regularly person helping-children) (words "yes. they are helping sick children.") (evidence E3) (turn 4) (hypothesis "'yes' to 'already cooperate with a nonprofit' may mean past giving rather than a regular contribution; that reading would be has-given-to"))
    (fact (asks-about person quality) (words "Are they good?") (evidence E5) (turn 6))
    (fact (asks-about person overhead) (words "For every $1 donation, how much will they spent on children? how much will they spend on administration?") (evidence E7) (turn 8))
    (fact (believes-effective person donate-all) (words "that is good.") (evidence E9) (turn 10))
    (fact (believes-effective person donate-a-little) (words "that is good.") (evidence E9) (turn 10))
    (fact (interested-in person helping-children-abroad) (words "sure. I would like to") (evidence E10) (turn 12))
    (fact (asks-for-some persuader helping-children-abroad) (words "You can feel free to donate as much as you want") (evidence E11) (turn 13))
    (fact (spare-only person small-part) (words "I can donate $1") (evidence E12) (turn 14) (hypothesis "'I can donate $1' may name only the part chosen, not a limit on what can be spared; under that reading no state is written")))
  (targets
    (target donate-a-little (words "I can donate $1") (evidence E12) (turn 14)))
  (statements
)
  (answer-with most-specific-chain))
