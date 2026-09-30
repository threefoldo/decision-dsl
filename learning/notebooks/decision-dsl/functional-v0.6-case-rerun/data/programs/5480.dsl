(decision donation-5480
  (uses pfg-donation-v5)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "Would you like to help them out?") (evidence E5) (turn 7))
    (event (asks-for persuader donate-a-little) (words "You can't donate even 20 pennies to these poor little people that your tax dollars have helped to mercilessly assassinate!") (evidence E7) (turn 9))
    (event (asks-for-some persuader helping-children-abroad) (words "So you can't donate at all?") (evidence E11) (turn 13)))
  (states
    (state (needed-for money essentials) (words "sorry i cant im in need myself") (evidence E6) (turn 8))
    (state (none-to-spare person money) (words "i would love to but i have 0 too my name.") (evidence E8) (turn 10))
    (state (needed-for money essentials) (words "no sorry im trying to keep a roof over my head and not be homeless") (evidence E12) (turn 14)))
  (preferences
    (preference (interested-in person helping-children-abroad) (words "i would love to but i have 0 too my name.") (evidence E8) (turn 10) (hypothesis "politeness softening the refusal, not a want")))
  (habits
    (habit (holds-choice person) (words "no sorry im trying to keep a roof over my head and not be homeless") (evidence E13) (turn 14)))
  (statements
    (choice give-nothing (words "sorry i cant im in need myself") (evidence E6) (turn 8))
    (choice give-nothing (words "no sorry im trying to keep a roof over my head and not be homeless") (evidence E12) (turn 14))))
