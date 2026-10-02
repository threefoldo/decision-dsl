(decision donation-8302
  (uses discovered-v1)
  (events
    (event (asks-about person task) (words "Am I supposed to come up with a topic to discuss?") (evidence E3) (turn 4))
    (event (asks-for-some persuader helping-children-abroad) (words "Would you consider making a donation from your task payment?") (evidence E4) (turn 5))
    (event (gave-example persuader charity) (words "But I still try to give back and help others, even if it's just a measly dollar to help someone buy a burger.") (evidence E13) (turn 9))
    (event (stopped-giving person charity) (words "Just not doing it right now.") (evidence E15) (turn 10))
    (event (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now? Your donation will be directly deducted from your task payment. You can choose any amount from $0 to all your payment ($2).") (evidence E19) (turn 15)))
  (states
    (state (moved-by-need person helping-children) (words "Yes it does.") (evidence E8) (turn 8))
    (state (regrets person corrupt-governments) (words "It's unfortunate that some people have to live under the rule of extremely corrupt governments.") (evidence E9) (turn 8) (hypothesis "aid may not reach children under such governments, a doubt about the gift (doubts-effect person donate-a-little / donate-all)"))
    (state (regrets person high-tuition) (words "It's also unfortunate that a semester of university in the US should be $700 adjusted for inflation from 1975 but instead it's  tens of thousands of dollars.") (evidence E10) (turn 8))
    (state (regrets person inequality) (words "The wealthy run the world and we're here doing bullshit for $2.") (evidence E11) (turn 8))
    (state (means-limited person money) (words "The struggle is real") (evidence E12) (turn 8) (hypothesis "a general remark that life is hard, not about their own means")))
  (beliefs
    (belief (pessimistic-about person world-condition) (words "But probably not because money talks") (evidence E18) (turn 14) (hypothesis "a doubt that a gift would help (doubts-effect person donate-a-little / donate-all); manager: only as hypothesis")))
  (habits
    (habit (contributes-regularly person charity) (words "I also donate from time to time.") (evidence E14) (turn 10) (hypothesis "occasional giving, not regular: only (has-given-to person charity)")))
  (actions
    (action (does persuader appeals-to-feeling) (words "Does your heart no go out to the suffering that children go through on a daily basis in order to get basic needs such as water and food?") (evidence E7) (turn 7))
    (action (does person changes-subject) (words "Are you receiving any indication when this is over?") (evidence E17) (turn 10)))
  (statements
    (choice give-nothing (words "No.") (evidence E5) (turn 6))
    (choice give-nothing (words "I would like to donate $0") (evidence E20) (turn 16))
    (reason (for E5) (means-limited person money) (words "The struggle is real") (evidence E12) (turn 8))
    (reason (for E5) (stopped-giving person charity) (words "Just not doing it right now.") (evidence E15) (turn 10))))
