(decision donation-5480
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-for-some persuader helping-children-abroad) (words "After Obama initiated his massive drone strikes on Yemen and Syria there are lots of children who are in peril. Would you like to help them out?") (evidence E3) (turn 7))
    (fact (means-limited person money) (words "sorry i cant im in need myself") (evidence E4) (turn 8))
    (fact (asks-for persuader donate-a-little) (words "You can't donate even 20 pennies to these poor little people that your tax dollars have helped to mercilessly assassinate!") (evidence E5) (turn 9))
    (fact (interested-in person helping-children-abroad) (words "i would love to but i have 0 too my name.") (evidence E6) (turn 10) (hypothesis "a polite softening of the refusal rather than a real wish to give"))
    (fact (none-to-spare person money) (words "i would love to but i have 0 too my name.") (evidence E6) (turn 10))
    (fact (means-limited person money) (words "iim disabled i have a ebt card") (evidence E7) (turn 12))
    (fact (asks-for-some persuader helping-children-abroad) (words "So you can't donate at all?") (evidence E8) (turn 13))
    (fact (needed-for money essentials) (words "no sorry im trying to keep a roof over my head and not be homeless") (evidence E9) (turn 14)))
  (targets
    (target give-nothing (words "sorry i cant im in need myself") (evidence E4) (turn 8))
    (target give-nothing (words "no sorry im trying to keep a roof over my head and not be homeless") (evidence E9) (turn 14)))
  (statements
)
  (answer-with most-specific-chain))
