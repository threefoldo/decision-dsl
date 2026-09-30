(decision donation-3771
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-for-some persuader helping-children-abroad) (words "I was wondering if you would like to donate some of your payment(between $0 and $2) to them?") (evidence E3) (turn 17))
    (fact (interested-in person helping-children-abroad) (words "I sure would!") (evidence E4) (turn 18))
    (fact (asks-about person where-donation-goes) (words "Do you know what part of the charity my donation would go to?") (evidence E5) (turn 18))
    (fact (believes-effective person donate-all) (words "That sounds great!") (evidence E7) (turn 20))
    (fact (believes-effective person donate-a-little) (words "That sounds great!") (evidence E7) (turn 20))
    (fact (rapport-with person persuader) (words "Well, I couldn't be awesome without my awesome partner!") (evidence E11) (turn 22)))
  (targets
    (target donate-a-little (words "I will donate a dollar!") (evidence E8) (turn 20)))
  (statements
)
  (answer-with most-specific-chain))
