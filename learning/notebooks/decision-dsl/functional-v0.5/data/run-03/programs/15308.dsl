(decision donation-15308
  (uses pfg-donation-v4)
  (events
    (event (asks-for persuader donate-a-little) (words "Would you be willing to donate a small amount as well?") (evidence E9) (turn 9))
    (event (has-given-to person helping-locally) (words "I have donated  them.") (evidence E17) (turn 18)))
  (states
    (state (moved-by-need person helping-locally) (words "I felt so bad for all.") (evidence E19) (turn 20)))
  (preferences
    (preference (interested-in person helping-children-abroad) (words "Yes, sure I will also like to donate them.") (evidence E10) (turn 10) (hypothesis "a committed gift with no amount (a choice, donate) rather than a want"))
    (preference (interested-in person helping-children-abroad) (words "Let's save a family.") (evidence E14) (turn 12)))
  (habits
    (habit (contributes-regularly person charity) (words "yes,I like to donate.") (evidence E4) (turn 4) (hypothesis "a liking for giving rather than a regular practice; and it may have no bearing on this gift"))
    (habit (contributes-regularly person helping-locally) (words "So, I doing my best for them by small  donation and small things like food,clothes") (evidence E20) (turn 20) (because (moved-by-need person helping-locally))))
  (statements
    (choice donate-a-little (words "I like to donate 0.40.") (evidence E13) (turn 12))
    (choice donate-a-little (by persuader) (words "I am going to donate part of my payment from this task to them, just a small amount.") (evidence E8) (turn 9))
    (choice donate-a-little (by persuader) (words "I think I will donate .40") (evidence E12) (turn 11))
    (judgment (approves person helping-children-abroad) (words "Really, that's a great to hear.") (evidence E7) (turn 8))))
