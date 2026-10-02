(decision donation-15308
  (uses discovered-v1)
  (events
    (event (takes persuader donate-a-little) (words "I am going to donate part of my payment from this task to them, just a small amount.") (evidence E8) (turn 9))
    (event (takes persuader donate-a-little) (words "I think I will donate .40") (evidence E12) (turn 11)))
  (events
    (event (asks-for persuader donate-a-little) (words "Would you be willing to donate a small amount as well?") (evidence E9) (turn 9))
    (event (has-given-to person local-causes) (words "I have donated  them.") (evidence E17) (turn 18)))
  (states
    (state (knows-little-about person helping-children-abroad) (words "Yes, but not that much") (evidence E5) (turn 6))
    (state (moved-by-need person local-causes) (words "I felt so bad for all.") (evidence E19) (turn 20)))
  (habits
    (habit (contributes-regularly person charity) (words "yes,I like to donate.") (evidence E4) (turn 4))
    (habit (contributes-regularly person local-causes) (words "So, I doing my best for them by small  donation and small things like food,clothes") (evidence E20) (turn 20) (because (moved-by-need person local-causes))))
  (statements
    (choice (one-of donate-all donate-a-little) (words "Yes, sure I will also like to donate them.") (evidence E10) (turn 10))
    (choice donate-a-little (words "I like to donate 0.40.") (evidence E13) (turn 12))
    (choice donate-a-little (by persuader) (words "I am going to donate part of my payment from this task to them, just a small amount.") (evidence E8) (turn 9))
    (choice donate-a-little (by persuader) (words "I think I will donate .40") (evidence E12) (turn 11))
    (reason (for E13) (aims-at person saving-a-family) (words "Let's save a family.") (evidence E14) (turn 12))
    (judgment (approves person helping-children-abroad) (words "Really, that's a great to hear.") (evidence E7) (turn 8))
    (judgment (approves person donate-a-little) (words "We can save a family but our donation really help them a little.") (evidence E16) (turn 14))
    (claim (believes-effective persuader donate-a-little) (by persuader) (words "It looks like it costs .77 a day can shelter a family.") (evidence E11) (turn 11))))
