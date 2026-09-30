(decision donation-10077
  (uses pfg-donation-v4)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "would you donate") (evidence E3) (turn 3)))
  (states
    (state (moved-by-need person helping-children) (words "Yes they do, many children with many different types of disabilities.") (evidence E12) (turn 16) (hypothesis "agrees that Shriners' patients need it (another charity), a remark rather than a stated feeling about this gift")))
  (preferences
    (preference (interested-in person helping-children) (words "ok, yes I probably would.") (evidence E6) (turn 6))
    (preference (interested-in person helping-children) (words "So, we're in agreement, we would both contribute to this charity?") (evidence E13) (turn 18)))
  (statements
    (choice (one-of donate-all donate-a-little) (by persuader) (words "me too even its 5 dollar") (evidence E8) (turn 7))
    (choice (one-of donate-all donate-a-little) (by persuader) (words "i would do 5") (evidence E14) (turn 19))
    (choice (one-of donate-all donate-a-little) (words "I will donate 25") (evidence E15) (turn 20))))
