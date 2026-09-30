(decision donation-12167
  (uses pfg-donation-v5)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "i'm supposed to get you to donate to the charity") (evidence E6) (turn 11))
    (event (asks-about person helping-children-abroad) (words "Do you know what charity?") (evidence E7) (turn 12))
    (event (asks-about person amount) (words "how much should I 'donate\\'?") (evidence E12) (turn 18))
    (event (asks-for persuader donate-a-little) (words "like a buck or something is usual for hits on mturk") (evidence E14) (turn 19))
    (event (names-amount person one-million-theoretical-dollars) (words "I was thinking I'd donate 1 million theoretical dollars") (evidence E15) (turn 20)))
  (beliefs
    (belief (takes-task-as person theoretical-donation) (words "Okay, I don't know if I'm just supposed to donate theoretical dollars or what?") (evidence E8) (turn 14) (hypothesis "they only do not know whether the money is real; the reading that it is real is as open"))
    (belief (takes-task-as person finishing-the-hit) (words "well i know we need to communicate 10 times and this would be number 9 so hopefully something will pop up after one more message each") (evidence E11) (turn 18)))
  (preferences
    (preference (interested-in person helping-children-abroad) (words "I mean why wouldn't I donate to save the children?") (evidence E9) (turn 14)))
  (statements
    (choice donate-a-little (words "but lets just say 1 dollar to be safe") (evidence E16) (turn 20))
    (choice donate-a-little (words "1 dollar it is!") (evidence E20) (turn 22))))
