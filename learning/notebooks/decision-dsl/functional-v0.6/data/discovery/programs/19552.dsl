(decision donation-19552
  (uses discovered-v1)
  (events
    (event (asks-about person persuader-giving) (words "do you donate any charity?") (evidence E5) (turn 8))
    (event (has-given-to person charity) (words "yea! just for 5 are 8 times") (evidence E7) (turn 12))
    (event (claims-amount person 500) (words "dottaly $500 dollar..") (evidence E9) (turn 14)))
  (states
    (state (knows-of person helping-children) (words "yes, i know.") (evidence E12) (turn 20)))
  (preferences
    (preference (values person helping-children) (words "children's future life support the charity") (evidence E13) (turn 20) (hypothesis "the words may say that the charity supports children's future, not that the person supports it; other reading: (believes-effective person donate-a-little)")))
  (actions
    (action (does person raises-charity-topic) (words "then u know children's charity?") (evidence E4) (turn 6))
    (action (does person changes-subject) (words "then are you married?") (evidence E10) (turn 16))))
