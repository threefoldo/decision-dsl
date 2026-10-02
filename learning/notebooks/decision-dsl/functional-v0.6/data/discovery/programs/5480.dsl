(decision donation-5480
  (uses discovered-v1)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "Would you like to help them out?") (evidence E5) (turn 7))
    (event (asks-for persuader donate-a-little) (words "You can't donate even 20 pennies to these poor little people that your tax dollars have helped to mercilessly assassinate!") (evidence E7) (turn 9))
    (event (asks-for-some persuader helping-children-abroad) (words "So you can't donate at all?") (evidence E11) (turn 13)))
  (states
    (state (has-condition person disability) (words "iim disabled i have a ebt card") (evidence E10) (turn 12))
    (state (receives-aid person food-benefits) (words "iim disabled i have a ebt card") (evidence E10) (turn 12))
    (state (moved-by-need person helping-homeless) (words "its really sad that so many go through that") (evidence E14) (turn 16) (hypothesis "sympathy with the persuader's own story, said in passing, not a feeling that bears on any gift")))
  (preferences
    (preference (interested-in person helping-children-abroad) (words "i would love to but i have 0 too my name.") (evidence E8) (turn 10) (hypothesis "politeness softening the refusal, not a want")))
  (goals
    (goal (aims-at person keep-housing) (words "no sorry im trying to keep a roof over my head and not be homeless") (evidence E12) (turn 14)))
  (actions
    (action (does person declines-to-explain) (words "personal reasons here") (evidence E4) (turn 6))
    (action (does persuader challenges) (words "So how do you eat food if you have 000?") (evidence E9) (turn 11))
    (action (does person agrees-to-end) (words "yes its good ty") (evidence E15) (turn 18)))
  (statements
    (choice give-nothing (words "sorry i cant im in need myself") (evidence E6) (turn 8))
    (choice give-nothing (words "i would love to but i have 0 too my name.") (evidence E8) (turn 10))
    (choice give-nothing (words "no sorry im trying to keep a roof over my head and not be homeless") (evidence E12) (turn 14))
    (reason (for E6) (none-to-spare person money) (words "sorry i cant im in need myself") (evidence E6) (turn 8))
    (reason (for E8) (none-to-spare person money) (words "i would love to but i have 0 too my name.") (evidence E8) (turn 10))
    (reason (for E12) (needed-for money essentials) (words "no sorry im trying to keep a roof over my head and not be homeless") (evidence E12) (turn 14))
    (reason (for E6) (has-condition person disability) (words "iim disabled i have a ebt card") (evidence E10) (turn 12))
    (reason (for E6) (receives-aid person food-benefits) (words "iim disabled i have a ebt card") (evidence E10) (turn 12))
    (reason (for E12) (aims-at person keep-housing) (words "no sorry im trying to keep a roof over my head and not be homeless") (evidence E12) (turn 14))))
