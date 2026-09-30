(decision donation-15308
  (uses pfg-donation-v4)
  (events
    (event (takes persuader donate-a-little) (words "I am going to donate part of my payment from this task to them, just a small amount.") (evidence E8) (turn 9))
    (event (asks-for persuader donate-a-little) (words "Would you be willing to donate a small amount as well?") (evidence E9) (turn 9))
    (event (has-given-to person charity) (words "I have donated  them.") (evidence E17) (turn 18)))
  (beliefs
    (belief (small-is-enough person helping-children) (words "We can save a family but our donation really help them a little.") (evidence E16) (turn 14) (hypothesis "the gift helps only a little, not enough (worries-too-little)")))
  (preferences
    (preference (interested-in person charity) (words "Let's save a family.") (evidence E14) (turn 12))
    (preference (moved-by-need person local-need) (words "I felt so bad for all.") (evidence E19) (turn 20)))
  (habits
    (habit (contributes-regularly person charity) (words "yes,I like to donate.") (evidence E4) (turn 4) (hypothesis "the giving elsewhere has no bearing on this request (step 3 marks it a hypothesis)"))
    (habit (contributes-regularly person charity) (words "So, I doing my best for them by small  donation and small things like food,clothes") (evidence E20) (turn 20) (hypothesis "the giving is to local people in need only (local-need), with no bearing on this charity")))
  (statements
    (choice (one-of donate-all donate-a-little) (words "Yes, sure I will also like to donate them.") (evidence E10) (turn 10))
    (choice donate-a-little (words "I like to donate 0.40.") (evidence E13) (turn 12))
    (approval (approves person helping-children-abroad) (words "Really, that's a great to hear.") (evidence E7) (turn 8))))
