(decision donation-12167
  (uses pfg-donation-v4)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (takes-task-as person theoretical-donation) (words "Okay, I don't know if I'm just supposed to donate theoretical dollars or what?") (evidence E8) (turn 14) (hypothesis "they are unsure, not convinced: they may take the money as real"))
    (fact (values person completing-the-task) (words "Well given the limited instructions after the survey, at least we're trying to honestly figure out how to complete this task.") (evidence E5) (turn 10))
    (fact (puts-first person completing-the-task) (words "fingers crossed we can submit after this") (evidence E17) (turn 20) (hypothesis "they only want the conversation to end, and any answer, including 0, would do"))
    (fact (asks-for-some persuader helping-children-abroad) (words "i'm supposed to get you to donate to the charity") (evidence E6) (turn 11))
    (fact (asks-about person helping-children-abroad) (words "Do you know what charity?") (evidence E7) (turn 12))
    (fact (interested-in person helping-children) (words "I mean why wouldn't I donate to save the children?") (evidence E9) (turn 14))
    (fact (takes-task-as person being-gamed) (words "It's telling us not to game the task but I kinda think we're getting gamed") (evidence E10) (turn 16) (hypothesis "only a remark about the vague instructions, with no bearing on what a gift would cost"))
    (fact (asks-about person amount) (words "how much should I 'donate\\'?") (evidence E12) (turn 18))
    (fact (asks-for-some persuader helping-children-abroad) (words "i think any amount you want?") (evidence E13) (turn 19))
    (fact (asks-for persuader donate-a-little) (words "like a buck or something is usual for hits on mturk") (evidence E14) (turn 19))
    (fact (names-amount person one-million-theoretical-dollars) (words "I was thinking I'd donate 1 million theoretical dollars") (evidence E15) (turn 20)))
  (targets
    (target donate-a-little (words "but lets just say 1 dollar to be safe") (evidence E16) (turn 20))
    (target donate-a-little (words "1 dollar it is!") (evidence E20) (turn 22)))
  (statements
)
  (answer-with most-specific-chain))
