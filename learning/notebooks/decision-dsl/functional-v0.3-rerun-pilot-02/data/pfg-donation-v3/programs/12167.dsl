(decision donation-12167
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-about person helping-children-abroad) (words "Do you know what charity?") (evidence E5) (turn 12))
    (fact (takes-task-as person theoretical-donation) (words "Okay, I don't know if I'm just supposed to donate theoretical dollars or what?") (evidence E6) (turn 14) (hypothesis "unsure whether the money is real; the cut to $1 'to be safe' (E12) may mean they treated it as possibly real"))
    (fact (names-amount person one-million-dollars) (words "I was thinking I'd donate 1 million theoretical dollars, but lets just say 1 dollar to be safe, fingers crossed we can submit after this") (evidence E12) (turn 20))
    (fact (asks-about person amount) (words "how much should I 'donate\\'?") (evidence E10) (turn 18))
    (fact (asks-for persuader donate-a-little) (words "i think any amount you want? like a buck or something is usual for hits on mturk") (evidence E11) (turn 19))
    (fact (asks-for-some persuader helping-children-abroad) (words "i'm supposed to get you to donate to the charity") (evidence E4) (turn 11)))
  (targets
    (target donate-a-little (words "I was thinking I'd donate 1 million theoretical dollars, but lets just say 1 dollar to be safe, fingers crossed we can submit after this") (evidence E12) (turn 20))
    (target donate-a-little (words "we did  it! 1 dollar it is!") (evidence E13) (turn 22)))
  (statements
    (approval (approves person helping-children-abroad) (words "I mean why wouldn't I donate to save the children?") (evidence E7)))
  (answer-with most-specific-chain))
