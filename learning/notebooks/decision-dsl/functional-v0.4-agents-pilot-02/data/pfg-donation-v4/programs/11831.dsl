(decision donation-11831
  (uses pfg-donation-v4)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-for persuader donate-all) (words "You should donate your pay to Save the Children.") (evidence E3) (turn 1))
    (fact (feels-duty person helping-children-abroad) (words "Yes, I do believe that donating to Save the Children is the right thing to do.") (evidence E5) (turn 2))
    (fact (asks-for persuader donate-all) (words "Good, so you're in agreement to donate your $2 to Save the Children?") (evidence E6) (turn 3))
    (fact (values person charity) (words "No, I am all about charities, especially charities that have to do with children.") (evidence E9) (turn 8))
    (fact (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now? Your donation will be directly deducted from your task payment. You can choose any amount from $0 to all your payment.") (evidence E11) (turn 13))
    (fact (takes-task-as person obligatory-question) (words "I will choose $0, thank you for asking the obligatory question.") (evidence E12) (turn 14) (hypothesis "the person treats the study's donation question as a formality, not the decision posed; other reading: 'thank you for asking the obligatory question' is only politeness"))
    (fact (asks-for persuader donate-all) (words "You already agreed to donate $2.") (evidence E15) (turn 15)))
  (targets
    (target donate-all (words "Yes, I am in agreement to donate $2 to Save the Children.") (evidence E7) (turn 4))
    (target give-nothing (words "I will choose $0, thank you for asking the obligatory question.") (evidence E12) (turn 14))
    (target donate-all (words "Oh yes, I forgot already its too early here...sorry...yes, $2.00.") (evidence E16) (turn 16)))
  (statements
)
  (answer-with most-specific-chain))
