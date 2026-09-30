(decision donation-10077
  (uses pfg-donation-v4)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-for-some persuader helping-children) (words "would you donate") (evidence E3) (turn 3))
    (fact (asks-about person charity) (words "to what charity?") (evidence E4) (turn 4))
    (fact (interested-in person helping-children) (words "ok, yes I probably would.") (evidence E6) (turn 6))
    (fact (names-amount person 25-a-month) (words "About 25 a month") (evidence E7) (turn 6))
    (fact (names-amount persuader 5-dollars) (words "me too even its 5 dollar") (evidence E8) (turn 7))
    (fact (asks-about person cause-of-gift) (words "Do you think it's about children needing food or about disabilities in children?") (evidence E9) (turn 8))
    (fact (moved-by-need person helping-children) (words "Yes they do, many children with many different types of disabilities.") (evidence E12) (turn 16) (hypothesis "the need named is that of Shriners' patients and bears on the gift in mind; other reading: Shriners is only an example of giving for children, and the remark does not bear on this gift"))
    (fact (asks-about person other-amount) (words "Yes, they ask for 50 dollars a month, would you ever give that much?") (evidence E11) (turn 14))
    (fact (names-amount persuader 5-dollars) (words "i would do 5") (evidence E14) (turn 19)))
  (targets
    (target (one-of donate-all donate-a-little) (words "I will donate 25") (evidence E15) (turn 20)))
  (statements
)
  (answer-with most-specific-chain))
