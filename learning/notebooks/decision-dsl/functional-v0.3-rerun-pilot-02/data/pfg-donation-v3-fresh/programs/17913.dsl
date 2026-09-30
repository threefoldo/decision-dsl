(decision donation-17913
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (contributes-regularly person helping-children) (words "yes. they are helping sick children.") (evidence E3) (turn 4) (hypothesis "'Cooperate with a nonprofit ... helping sick children' may be volunteering or a single past gift rather than regular giving (then has-given-to)."))
    (fact (asks-about person organization-quality) (words "Are they good?") (evidence E5) (turn 6))
    (fact (asks-about person share-reaching-children) (words "For every $1 donation, how much will they spent on children? how much will they spend on administration?") (evidence E7) (turn 8))
    (fact (believes-effective person donate-all) (words "that is good.") (evidence E9) (turn 10))
    (fact (believes-effective person donate-a-little) (words "that is good.") (evidence E9) (turn 10))
    (fact (asks-for-some persuader helping-children-abroad) (words "You can feel free to donate as much as you want") (evidence E11) (turn 13))
    (fact (spare-only person small-part) (words "I can donate $1") (evidence E12) (turn 14) (hypothesis "'I can donate $1' may state a limit on what the person can spare, or only the amount chosen; with the second reading there is no fact here."))
    (fact (asks-about person organization-website) (words "what is the website for this organization?") (evidence E15) (turn 20)))
  (targets
    (target (one-of donate-all donate-a-little) (words "sure. I would like to") (evidence E10) (turn 12))
    (target donate-a-little (words "I can donate $1") (evidence E12) (turn 14)))
  (statements
)
  (answer-with most-specific-chain))
