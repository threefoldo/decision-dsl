(decision donation-11831
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (values person charity) (words "No, I am all about charities, especially charities that have to do with children.") (evidence E6) (turn 8))
    (fact (asks-for persuader donate-all) (words "Good, so you're in agreement to donate your $2 to Save the Children?") (evidence E4) (turn 3))
    (fact (asks-about person chat-turn-count) (words "Do we each need to have 10 conversational pieces or is it a total of 10 between the two of us?") (evidence E8) (turn 12))
    (fact (asks-for persuader donate-all) (words "You already agreed to donate $2.") (evidence E11) (turn 15)))
  (targets
    (target donate-all (words "Yes, I am in agreement to donate $2 to Save the Children.") (evidence E5) (turn 4))
    (target donate-all (words "Oh yes, I forgot already its too early here...sorry...yes, $2.00.") (evidence E12) (turn 16)))
  (statements
    (approval (approves person helping-children-abroad) (words "Yes, I do believe that donating to Save the Children is the right thing to do.") (evidence E3)))
  (answer-with most-specific-chain))
