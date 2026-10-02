(decision donation-12167
  (uses discovered-v1)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "i'm supposed to get you to donate to the charity") (evidence E6) (turn 11))
    (event (asks-about person helping-children-abroad) (words "Do you know what charity?") (evidence E7) (turn 12))
    (event (asks-about person gift-amount) (words "how much should I 'donate\\'?") (evidence E12) (turn 18))
    (event (answers persuader person gift-amount) (words "i think any amount you want?") (evidence E13) (turn 19))
    (event (asks-for persuader donate-a-little) (words "like a buck or something is usual for hits on mturk") (evidence E14) (turn 19))
    (event (names-amount person theoretical-1000000) (words "I was thinking I'd donate 1 million theoretical dollars") (evidence E15) (turn 20)))
  (states
    (state (knows-little-about person task) (words "doing well, i'm not really sure what the task at hand is though!") (evidence E3) (turn 4)))
  (beliefs
    (belief (takes-task-as person reaching-a-donation-agreement) (words "I don't think I missed any instructions but what I've noticed is that I'm supposed to start a conversation about a children's charity and there is supposed to be a donation agreement...") (evidence E4) (turn 6))
    (belief (takes-task-as person theoretical-donation) (words "Okay, I don't know if I'm just supposed to donate theoretical dollars or what?") (evidence E8) (turn 14) (hypothesis "said as a question ('I don't know if'); they are unsure whether the dollars are real"))
    (belief (takes-task-as person manipulation) (words "It's telling us not to game the task but I kinda think we're getting gamed") (evidence E10) (turn 16))
    (belief (takes-task-as person ten-message-exchange) (words "well i know we need to communicate 10 times and this would be number 9 so hopefully something will pop up after one more message each") (evidence E11) (turn 18)))
  (preferences
    (preference (interested-in person helping-children-abroad) (words "I mean why wouldn't I donate to save the children?") (evidence E9) (turn 14) (hypothesis "a rhetorical question; may be a judgment of the gift rather than a want; other reading: (approves person helping-children-abroad)")))
  (goals
    (goal (aims-at person completing-the-task) (words "Well given the limited instructions after the survey, at least we're trying to honestly figure out how to complete this task.") (evidence E5) (turn 10))
    (goal (aims-at person completing-the-task) (words "fingers crossed we can submit after this") (evidence E17) (turn 20)))
  (statements
    (choice donate-a-little (words "but lets just say 1 dollar to be safe") (evidence E16) (turn 20))
    (choice donate-a-little (words "1 dollar it is!") (evidence E20) (turn 22))
    (judgment (approves persuader donate-a-little) (words "a dollar sounds great!") (evidence E19) (turn 21))))
