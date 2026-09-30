(decision donation-15308
  (uses pfg-donation-v6)
  (events
    (event (asks-for persuader donate-a-little) (words "Would you be willing to donate a small amount as well?") (evidence E9) (turn 9))
    (event (has-given-to person helping-locals) (words "I have donated  them.") (evidence E17) (turn 18)))
  (states
    (state (moved-by-need person helping-locals) (words "I felt so bad for all.") (evidence E19) (turn 20)))
  (preferences
    (preference (interested-in person helping-children-abroad) (words "Yes, sure I will also like to donate them.") (evidence E10) (turn 10)))
  (habits
    (habit (contributes-regularly person charity) (words "yes,I like to donate.") (evidence E4) (turn 4) (hypothesis "a liking to donate; how often is not said, so it may be only (has-given-to person charity)"))
    (habit (contributes-regularly person helping-locals) (words "So, I doing my best for them by small  donation and small things like food,clothes") (evidence E20) (turn 20) (because (moved-by-need person helping-locals))))
  (statements
    (choice donate-a-little (by persuader) (words "I am going to donate part of my payment from this task to them, just a small amount.") (evidence E8) (turn 9))
    (choice donate-a-little (by persuader) (words "I think I will donate .40") (evidence E12) (turn 11))
    (choice donate-a-little (words "I like to donate 0.40.") (evidence E13) (turn 12))
    (reason (for E13) (says "to save a family") (words "Let's save a family.") (evidence E14) (turn 12))
    (judgment (approves person helping-children-abroad) (words "Really, that's a great to hear.") (evidence E7) (turn 8))
    (claim (says "Save the Children helps children in developing countries get basic needs met") (by persuader) (words "They help children in developing countries and get the basic needs met.") (evidence E6) (turn 7))
    (claim (says "77 cents a day can shelter a family") (by persuader) (words "It looks like it costs .77 a day can shelter a family.") (evidence E11) (turn 11))
    (claim (says "their gift can save a family but helps only a little") (words "We can save a family but our donation really help them a little.") (evidence E16) (turn 14))
    (claim (says "thanks the person for donating .40 with the persuader") (by persuader) (words "thank you for donating the .40 to Save the Children with me!!") (evidence E21) (turn 21))))
