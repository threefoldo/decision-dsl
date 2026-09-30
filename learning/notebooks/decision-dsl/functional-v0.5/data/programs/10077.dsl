(decision donation-10077
  (uses pfg-donation-v4)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "would you donate") (evidence E3) (turn 3))
    (event (asks-about person recipient) (words "to what charity?") (evidence E4) (turn 4))
    (event (names-amount person 25-a-month) (words "About 25 a month") (evidence E7) (turn 6))
    (event (asks-about person gift-use) (words "Do you think it's about children needing food or about disabilities in children?") (evidence E9) (turn 8))
    (event (asks-about person persuader-amount) (words "Yes, they ask for 50 dollars a month, would you ever give that much?") (evidence E11) (turn 14)))
  (states
    (state (moved-by-need person helping-children) (words "Yes they do, many children with many different types of disabilities.") (evidence E12) (turn 16) (hypothesis "only agreement that Shriners' children with disabilities need it, a remark about another charity, not a feeling bearing on this gift")))
  (preferences
    (preference (interested-in person helping-children) (words "ok, yes I probably would.") (evidence E6) (turn 6))
    (preference (interested-in person helping-children-abroad) (words "So, we're in agreement, we would both contribute to this charity?") (evidence E13) (turn 18) (hypothesis "'this charity' may be Shriners Hospital, not Save the Children")))
  (statements
    (choice (one-of donate-all donate-a-little) (by persuader) (words "me too even its 5 dollar") (evidence E8) (turn 7))
    (choice (one-of donate-all donate-a-little) (by persuader) (words "i would do 5") (evidence E14) (turn 19))
    (choice (one-of donate-all donate-a-little) (words "I will donate 25") (evidence E15) (turn 20))
    (claim (says "the gift is for children (no charity named)") (by persuader) (words "im saying for children") (evidence E5) (turn 5))))
