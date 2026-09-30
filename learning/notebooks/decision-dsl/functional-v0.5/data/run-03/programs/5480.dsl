(decision donation-5480
  (uses pfg-donation-v4)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "Would you like to help them out?") (evidence E5) (turn 7))
    (event (asks-for persuader donate-a-little) (words "You can't donate even 20 pennies to these poor little people that your tax dollars have helped to mercilessly assassinate!") (evidence E7) (turn 9))
    (event (asks-for-some persuader helping-children-abroad) (words "So you can't donate at all?") (evidence E11) (turn 13)))
  (states
    (state (means-limited person money) (words "iim disabled i have a ebt card") (evidence E10) (turn 12) (hypothesis "names only how they eat (disabled, an EBT card), in answer to the challenge; the limit on money is read from the food benefit, not said")))
  (preferences
    (preference (interested-in person helping-children-abroad) (words "i would love to but i have 0 too my name.") (evidence E8) (turn 10) (hypothesis "'i would love to' is politeness softening the refusal, not a want")))
  (statements
    (choice give-nothing (words "sorry i cant im in need myself") (evidence E6) (turn 8))
    (choice give-nothing (words "i would love to but i have 0 too my name.") (evidence E8) (turn 10))
    (choice give-nothing (words "no sorry im trying to keep a roof over my head and not be homeless") (evidence E12) (turn 14))
    (reason (for E6) (none-to-spare person money) (words "sorry i cant im in need myself") (evidence E6) (turn 8))
    (reason (for E8) (none-to-spare person money) (words "i would love to but i have 0 too my name.") (evidence E8) (turn 10))
    (reason (for E12) (needed-for money essentials) (words "no sorry im trying to keep a roof over my head and not be homeless") (evidence E12) (turn 14))))
