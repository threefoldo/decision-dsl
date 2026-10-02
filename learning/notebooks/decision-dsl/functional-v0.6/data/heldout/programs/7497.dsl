(decision donation-7497
  (uses discovered-v1)
  (events
    (event (asks-about person helping-children-abroad) (words "Do they like feed kids or do stuff with education?") (evidence E4) (turn 6))
    (event (asks-about person helping-children-abroad) (words "What areas?") (evidence E5) (turn 6))
    (event (claims-effective persuader helping-children-abroad) (words "the researchers have made it very clear that all proceeds obtained are sent directly to the charity and to the childrens' needs.") (evidence E17) (turn 11))
    (event (has-given-to person charity) (words "A couple months ago I donated and did a fundraiser for CF.") (evidence E16) (turn 14))
    (event (claims-effective persuader helping-children-abroad) (words "Well, with Save the children you can donate any amount and you will have instant relief of the good that it does!") (evidence E18) (turn 17))
    (event (asks-for-some persuader helping-children-abroad) (words "Would you like to make a donation today?") (evidence E2) (turn 19))
    (event (offers-to-match persuader) (words "i will match your amount too.") (evidence E20) (turn 21)))
  (states
    (state (feels-good-about person helping-children-abroad) (words "Well that makes me feel better.") (evidence E10) (turn 12)))
  (beliefs
    (belief (distrusts person charity) (words "I always wonder about charities though and how much really goes to the people they are claiming to help.") (evidence E8) (turn 10) (hypothesis "wondering about charities in general, not distrust of them")))
  (preferences
    (preference (values person helping-children) (words "Kids are important.") (evidence E7) (turn 8))
    (preference (wants-assured-of person low-overhead) (words "I always want to make sure a good percentage of my money is going to help and not to bureaucracy.") (evidence E9) (turn 10))
    (preference (considers person donate-a-little) (words "Yes I will make a donation, however it might be small.") (evidence E12) (turn 20) (hypothesis "only lowering expectations; the amount is still open")))
  (statements
    (choice (one-of donate-all donate-a-little) (words "Yes I will make a donation, however it might be small.") (evidence E12) (turn 20))
    (judgment (approves person helping-children-abroad) (words "Sounds like they do some good things.") (evidence E6) (turn 8))
    (judgment (approves person helping-children-abroad) (words "Yeah that does sounds like an easy way to help.") (evidence E11) (turn 18))))
