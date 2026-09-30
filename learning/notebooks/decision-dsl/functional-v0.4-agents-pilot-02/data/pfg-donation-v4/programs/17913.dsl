(decision donation-17913
  (uses pfg-donation-v4)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (contributes-regularly person helping-children) (words "yes. they are helping sick children.") (evidence E6) (turn 4) (hypothesis "'cooperate' (turn 1) may mean volunteering rather than giving money; the fact holds for a contribution of either kind"))
    (fact (asks-about person recipient-quality) (words "Are they good?") (evidence E9) (turn 6))
    (fact (asks-about person share-reaching-children) (words "For every $1 donation, how much will they spent on children?") (evidence E12) (turn 8))
    (fact (asks-about person administration-cost) (words "how much will they spend on administration?") (evidence E13) (turn 8))
    (fact (believes-effective person donate-all) (words "that is good.") (evidence E15) (turn 10))
    (fact (believes-effective person donate-a-little) (words "that is good.") (evidence E15) (turn 10))
    (fact (asks-for-some persuader helping-children-abroad) (words "So, would you like to cooperate with this organization?") (evidence E16) (turn 11))
    (fact (interested-in person helping-children-abroad) (words "sure. I would like to") (evidence E17) (turn 12))
    (fact (asks-for-some persuader helping-children-abroad) (words "You can feel free to donate as much as you want, the research team will collect the donations and send it to Save The Children") (evidence E18) (turn 13))
    (fact (small-is-enough person helping-children) (words "yes. that is true.") (evidence E22) (turn 16) (hypothesis "polite agreement with the persuader's 'every dollar counts', not their own belief that a small gift achieves the goal"))
    (fact (asks-about person recipient-website) (words "what is the website for this organization?") (evidence E25) (turn 20)))
  (targets
    (target donate-a-little (words "I can donate $1") (evidence E19) (turn 14)))
  (statements
    (approval (approves person helping-children-abroad) (words "that is good.") (evidence E11)))
  (answer-with most-specific-chain))
