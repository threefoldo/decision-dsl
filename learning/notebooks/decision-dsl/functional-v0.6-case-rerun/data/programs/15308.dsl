(decision donation-15308
  (uses pfg-donation-v5)
  (events
    (event (takes persuader donate-a-little) (words "I am going to donate part of my payment from this task to them, just a small amount.") (evidence E8) (turn 9))
    (event (asks-for persuader donate-a-little) (words "Would you be willing to donate a small amount as well?") (evidence E9) (turn 9))
    (event (takes persuader donate-a-little) (words "I think I will donate .40") (evidence E12) (turn 11))
    (event (has-given-to person helping-locally) (words "I have donated  them.") (evidence E17) (turn 18)))
  (beliefs
    (belief (believes-effective person donate-a-little) (words "We can save a family but our donation really help them a little.") (evidence E16) (turn 14) (hypothesis "the gift helps only a little: (worries-too-little person donate-a-little)")))
  (preferences
    (preference (interested-in person helping-children-abroad) (words "Let's save a family.") (evidence E14) (turn 12))
    (preference (moved-by-need person helping-locally) (words "I felt so bad for all.") (evidence E19) (turn 20)))
  (habits
    (habit (contributes-regularly person charity) (words "yes,I like to donate.") (evidence E4) (turn 4) (hypothesis "gives now and then rather than regularly: (has-given-to person charity)"))
    (habit (contributes-regularly person helping-locally) (words "So, I doing my best for them by small  donation and small things like food,clothes") (evidence E20) (turn 20) (because (moved-by-need person helping-locally))))
  (statements
    (choice (one-of donate-all donate-a-little) (words "Yes, sure I will also like to donate them.") (evidence E10) (turn 10))
    (choice donate-a-little (words "I like to donate 0.40.") (evidence E13) (turn 12))
    (approval (approves person helping-children-abroad) (words "Really, that's a great to hear.") (evidence E7) (turn 8))))
