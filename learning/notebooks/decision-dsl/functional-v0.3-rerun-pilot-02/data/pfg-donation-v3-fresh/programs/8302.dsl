(decision donation-8302
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-for-some persuader helping-children-abroad) (words "Would you consider making a donation from your task payment?") (evidence E2) (turn 5))
    (fact (moves-action-later person donate-all) (words "No. Not at this time.") (evidence E3) (turn 6))
    (fact (moves-action-later person donate-a-little) (words "No. Not at this time.") (evidence E3) (turn 6))
    (fact (moved-by-need person helping-children-abroad) (words "Yes it does. Life is hard.") (evidence E5) (turn 8))
    (fact (doubts-effect person donate-all) (words "It's unfortunate that some people have to live under the rule of extremely corrupt governments.") (evidence E6) (turn 8) (hypothesis "general cynicism about corrupt governments, not aimed at this charity"))
    (fact (doubts-effect person donate-a-little) (words "It's unfortunate that some people have to live under the rule of extremely corrupt governments.") (evidence E6) (turn 8) (hypothesis "general cynicism about corrupt governments, not aimed at this charity"))
    (fact (keeps person task-pay) (words "The wealthy run the world and we're here doing bullshit for $2. The struggle is real") (evidence E8) (turn 8) (hypothesis "general venting about the pay that played no part in the refusal"))
    (fact (gave-example persuader charity) (words "But I still try to give back and help others, even if it's just a measly dollar to help someone buy a burger.") (evidence E9) (turn 9))
    (fact (has-given-to person charity) (words "I also donate from time to time.") (evidence E10) (turn 10))
    (fact (moves-action-later person donate-all) (words "Just not doing it right now.") (evidence E11) (turn 10))
    (fact (moves-action-later person donate-a-little) (words "Just not doing it right now.") (evidence E11) (turn 10))
    (fact (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now? Your donation will be directly deducted from your task payment. You can choose any amount from $0 to all your payment ($2).") (evidence E14) (turn 15)))
  (targets
    (target give-nothing (words "No. Not at this time.") (evidence E3) (turn 6))
    (target give-nothing (words "I would like to donate $0") (evidence E15) (turn 16)))
  (statements
)
  (answer-with most-specific-chain))
