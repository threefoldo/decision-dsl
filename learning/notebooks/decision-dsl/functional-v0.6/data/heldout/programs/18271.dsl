(decision donation-18271
  (uses discovered-v1)
  (events
    (event (asks-for persuader donate-all) (words "would you like to donate $2 to save the children") (evidence E1) (turn 1))
    (event (asks-about person persuader-giving) (words "have you donated to save the kids?") (evidence E5) (turn 8))
    (event (gave-example persuader helping-children) (words "I have.  Several times.") (evidence E6) (turn 9))
    (event (answers persuader person helping-children-abroad) (words "it's helps children with education, healthcare, clothing, etc") (evidence E8) (turn 11))
    (event (asks-about person helping-children-abroad) (words "are they children across different countries?") (evidence E9) (turn 12))
    (event (asks-for persuader donate-a-little) (words "How much would you like to donate?  $1?") (evidence E12) (turn 15))
    (event (asks-about person match) (words "will you be matching my donation today?") (evidence E13) (turn 16))
    (event (offers-to-match persuader) (words "definitely.") (evidence E14) (turn 17)))
  (states
    (state (put-off-by person persuader) (words "that is rather abrupt") (evidence E2) (turn 2))
    (state (moved-by-need person helping-children) (words "i do agree they need help") (evidence E3) (turn 4) (hypothesis "'i do agree they need help' agrees with the persuader's claim; it may acknowledge the need without being moved by it"))
    (state (knows-little-about person helping-children-abroad) (words "i have only heard of save the children, but not sure what its for exactly.") (evidence E7) (turn 10))
    (state (feels-good-about person helping-children-abroad) (words "it is so nice to help the innocent children.") (evidence E17) (turn 20)))
  (habits
    (habit (contributes-regularly person charity) (words "i do often donate to charities through my kids school fundraisers.") (evidence E4) (turn 6)))
  (statements
    (choice (one-of donate-all donate-a-little) (words "i think i'd like to donate then.") (evidence E11) (turn 14))
    (choice donate-a-little (words "okay, I will do $1 then!") (evidence E15) (turn 18))
    (reason (for E15) (offers-to-match persuader) (words "okay, I will do $1 then!") (evidence E16) (turn 18))
    (judgment (approves person helping-children-abroad) (words "that sounds good. i think i'd like to donate then.") (evidence E10) (turn 14))))
