(decision donation-12167
  (uses pfg-donation-v6)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "i'm supposed to get you to donate to the charity") (evidence E6) (turn 11))
    (event (asks-about person helping-children-abroad) (words "Do you know what charity?") (evidence E7) (turn 12))
    (event (asks-about person amount) (words "how much should I 'donate\\'?") (evidence E12) (turn 18))
    (event (asks-for-some persuader helping-children-abroad) (words "i think any amount you want?") (evidence E13) (turn 19))
    (event (asks-for persuader donate-a-little) (words "like a buck or something is usual for hits on mturk") (evidence E14) (turn 19) (hypothesis "the words may instead be read as (asks-for-some persuader helping-children-abroad)") (alternative (asks-for-some persuader helping-children-abroad)))
    (event (names-amount person million-theoretical-dollars) (words "I was thinking I'd donate 1 million theoretical dollars") (evidence E15) (turn 20))
    (event (asks-for persuader donate-a-little) (words "a dollar sounds great!") (evidence E19) (turn 21)))
  (beliefs
    (belief (takes-task-as person theoretical-donation) (words "Okay, I don't know if I'm just supposed to donate theoretical dollars or what?") (evidence E8) (turn 14) (hypothesis "they are unsure; they may take the money as real")))
  (preferences
    (preference (puts-first person finishing-task) (words "Well given the limited instructions after the survey, at least we're trying to honestly figure out how to complete this task.") (evidence E5) (turn 10) (hypothesis "wants only to find out how to do the task; nothing links it to any amount"))
    (preference (puts-first person finishing-task) (words "fingers crossed we can submit after this") (evidence E17) (turn 20) (hypothesis "wants the conversation to end; any answer, including 0, would do")))
  (statements
    (choice donate-a-little (words "but lets just say 1 dollar to be safe") (evidence E16) (turn 20))
    (choice donate-a-little (words "1 dollar it is!") (evidence E20) (turn 22))
    (reason (for E16) (says "to be safe") (words "but lets just say 1 dollar to be safe") (evidence E16) (turn 20))
    (judgment (approves person helping-children-abroad) (words "I mean why wouldn't I donate to save the children?") (evidence E9) (turn 14))))
