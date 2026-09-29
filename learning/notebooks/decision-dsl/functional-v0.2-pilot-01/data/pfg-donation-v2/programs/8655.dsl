(decision donation-8655
  (uses pfg-donation-v2)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-for persuader donate-a-little) (words "I was wondering if you would be interested in donating a portion of your payment from this task towards a charity called Save the Children") (evidence E3))
    (fact (asks-about person efficiency) (words "how efficient are they as a charity though?") (evidence E5))
    (fact (values person helping-others) (words "I've always wanted to do volunteer work, but don't really know where to get started.") (evidence E12) (hypothesis "Said after the offer, about volunteering; it may be small talk rather than a value bearing on the gift.")))
  (targets
    (target donate-a-little (words "i'd be willing to contribute 50cents") (evidence E8) (turn 12)))
  (statements
)
  (answer-with most-specific-chain))
