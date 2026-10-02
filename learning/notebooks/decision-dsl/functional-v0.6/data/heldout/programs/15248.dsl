(decision donation-15248
  (uses discovered-v1)
  (events
    (event (asks-about persuader giving-habit) (words "Do you donate at all?") (evidence E1) (turn 3))
    (event (asks-about person persuader-gift) (words "Do you donate to them when you can?") (evidence E8) (turn 10))
    (event (asks-for persuader donate-a-little) (words "And you can donate just a few cents today after we finish!") (evidence E2) (turn 17))
    (event (asks-for-some persuader helping-children-abroad) (words "How much would you like to donate today?") (evidence E16) (turn 19)))
  (states
    (state (means-limited person money) (words "I don't always have extra money to give but even a dollar helps right?") (evidence E4) (turn 4))
    (state (knows-of person helping-children-abroad) (words "I have, but I don't know much about it.") (evidence E7) (turn 8))
    (state (knows-little-about person helping-children-abroad) (words "I have, but I don't know much about it.") (evidence E7) (turn 8))
    (state (moved-by-need person helping-children) (words "I feel bad for children that grow up with nothing.") (evidence E10) (turn 12))
    (state (moved-by-need person helping-children) (words "It's sad.") (evidence E12) (turn 14)))
  (beliefs
    (belief (small-is-enough person charity) (words "I don't always have extra money to give but even a dollar helps right?") (evidence E4) (turn 4))
    (belief (small-is-enough person charity) (words "That's a lot of money") (evidence E6) (turn 6) (hypothesis "'That's a lot of money' accepts that small gifts add up; other reading: a remark on the sum only"))
    (belief (knows-need person helping-children-locally) (words "Even here locally they talk about how kids in school only get one meal per day.") (evidence E11) (turn 14)))
  (preferences
    (preference (moves-action-later person look-into) (words "I will have to look into it.") (evidence E14) (turn 16) (hypothesis "other reading: (moves-action-later person donate-a-little) and donate-all: a deferral of the gift")))
  (habits
    (habit (contributes-regularly person charity) (words "I do when I can.") (evidence E3) (turn 4) (hypothesis "'I do when I can' is giving as a pattern; other reading: only occasional gifts: (has-given-to person charity)"))
    (habit (contributes-regularly person animal-rescue) (words "I donate to animal rescue when I can.") (evidence E9) (turn 10)))
  (statements
    (choice donate-a-little (words "Okay. I will do that.") (evidence E15) (turn 18))
    (choice donate-a-little (words "I'll donate $1") (evidence E17) (turn 20))
    (claim (small-is-enough persuader charity) (by persuader) (words "I did the math earlier, and if every person in the US were to give a nickel, that would be over 16 million!") (evidence E5) (turn 5))))
