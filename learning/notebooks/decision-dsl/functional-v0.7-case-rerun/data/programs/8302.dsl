(decision donation-8302
  (uses pfg-donation-v6)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "Would you consider making a donation from your task payment?") (evidence E4) (turn 5))
    (event (gave-example persuader charity) (words "But I still try to give back and help others, even if it's just a measly dollar to help someone buy a burger.") (evidence E13) (turn 9))
    (event (has-given-to person charity) (words "I also donate from time to time.") (evidence E14) (turn 10))
    (event (asks-about person task-end) (words "Are you receiving any indication when this is over?") (evidence E17) (turn 10))
    (event (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now? Your donation will be directly deducted from your task payment. You can choose any amount from $0 to all your payment ($2).") (evidence E19) (turn 15)))
  (states
    (state (moved-by-need person helping-children) (words "Yes it does.") (evidence E8) (turn 8))
    (state (means-limited person money) (words "The struggle is real") (evidence E12) (turn 8) (hypothesis "a general complaint about the world, not about their own means")))
  (beliefs
    (belief (doubts-effect person donate-all) (words "It's unfortunate that some people have to live under the rule of extremely corrupt governments.") (evidence E9) (turn 8) (hypothesis "it only says why children suffer, with no bearing on whether a gift reaches them"))
    (belief (doubts-effect person donate-a-little) (words "It's unfortunate that some people have to live under the rule of extremely corrupt governments.") (evidence E9) (turn 8) (hypothesis "it only says why children suffer, with no bearing on whether a gift reaches them"))
    (belief (doubts-effect person donate-all) (words "But probably not because money talks") (evidence E18) (turn 14) (hypothesis "a general remark answering the persuader's hope that the world will get better, not about the gift (manager: not doubt about this charity unless a hypothesis)"))
    (belief (doubts-effect person donate-a-little) (words "But probably not because money talks") (evidence E18) (turn 14) (hypothesis "a general remark answering the persuader's hope that the world will get better, not about the gift (manager: not doubt about this charity unless a hypothesis)")))
  (preferences
    (preference (moves-action-later person donate-all) (words "Just not doing it right now.") (evidence E15) (turn 10) (hypothesis "the other reading: their giving in general is paused, not this request put off"))
    (preference (moves-action-later person donate-a-little) (words "Just not doing it right now.") (evidence E15) (turn 10) (hypothesis "the other reading: their giving in general is paused, not this request put off")))
  (statements
    (choice give-nothing (words "No.") (evidence E5) (turn 6))
    (choice give-nothing (words "I would like to donate $0") (evidence E20) (turn 16))))
