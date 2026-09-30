(decision donation-12167
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-for-some persuader helping-children-abroad) (words "i'm supposed to get you to donate to the charity") (evidence E4) (turn 11))
    (fact (asks-about person charity) (words "Do you know what charity?") (evidence E5) (turn 12))
    (fact (interested-in person helping-children-abroad) (words "I mean why wouldn't I donate to save the children?") (evidence E7) (turn 14))
    (fact (takes-task-as person theoretical-donation) (words "Okay, I don't know if I'm just supposed to donate theoretical dollars or what?") (evidence E6) (turn 14) (hypothesis "they may treat the money as possibly real, as '1 dollar to be safe' (E12) suggests"))
    (fact (names-amount person one-million-theoretical-dollars) (words "I was thinking I'd donate 1 million theoretical dollars, but lets just say 1 dollar to be safe, fingers crossed we can submit after this") (evidence E12) (turn 20))
    (fact (puts-first person submitting-the-task) (words "well i know we need to communicate 10 times and this would be number 9 so hopefully something will pop up after one more message each") (evidence E9) (turn 18) (hypothesis "finishing may have pushed them to settle on any amount; it may only have shaped the timing"))
    (fact (asks-about person amount) (words "how much should I 'donate\\'?") (evidence E10) (turn 18))
    (fact (asks-for persuader donate-a-little) (words "i think any amount you want? like a buck or something is usual for hits on mturk") (evidence E11) (turn 19))
    (fact (takes-task-as person being-gamed) (words "It's telling us not to game the task but I kinda think we're getting gamed") (evidence E8) (turn 16)))
  (targets
    (target donate-a-little (words "I was thinking I'd donate 1 million theoretical dollars, but lets just say 1 dollar to be safe, fingers crossed we can submit after this") (evidence E12) (turn 20))
    (target donate-a-little (words "we did  it! 1 dollar it is!") (evidence E13) (turn 22)))
  (statements
)
  (answer-with most-specific-chain))
