(decision donation-10077
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-for-some persuader helping-children-abroad) (words "would you donate") (evidence E2) (turn 3))
    (fact (asks-about person which-charity) (words "to what charity?") (evidence E3) (turn 4))
    (fact (interested-in person helping-children-abroad) (words "ok, yes I probably would. About 25 a month") (evidence E5) (turn 6))
    (fact (names-amount person 25-a-month) (words "ok, yes I probably would. About 25 a month") (evidence E5) (turn 6))
    (fact (names-amount persuader 5-dollars) (words "me too even its 5 dollar") (evidence E6) (turn 7))
    (fact (asks-about person cause-of-charity) (words "Do you think it's about children needing food or about disabilities in children?") (evidence E7) (turn 8))
    (fact (moved-by-need person helping-children-abroad) (words "Yes they do, many children with many different types of disabilities.") (evidence E11) (turn 16) (hypothesis "the need named is of children with disabilities served by Shriners Hospital, not of the scenario's children abroad"))
    (fact (interested-in person helping-children-abroad) (words "So, we're in agreement, we would both contribute to this charity?") (evidence E12) (turn 18))
    (fact (names-amount persuader 5) (words "i would do 5") (evidence E13) (turn 19)))
  (targets
    (target (one-of donate-all donate-a-little) (words "I will donate 25") (evidence E14) (turn 20)))
  (statements
)
  (answer-with most-specific-chain))
