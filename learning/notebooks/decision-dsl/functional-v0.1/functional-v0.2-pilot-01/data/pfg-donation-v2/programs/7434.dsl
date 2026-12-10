(decision donation-7434
  (uses pfg-donation-v2)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (means-limited person money) (words "honestly money is tight") (evidence E14))
    (fact (none-to-spare person task-pay) (words "Yeah I know it's really sad too, I just can't part with the money.") (evidence E17))
    (fact (moved-by-need person helping-children) (words "Yeah I know it's really sad too, I just can't part with the money.") (evidence E17))
    (fact (small-is-enough person helping-children) (words "That's a bit steep for me, I think any donation amount would help honestly.") (evidence E7))
    (fact (asks-about person where-the-money-goes) (words "If I choose to donate today where would my money go, specifically.") (evidence E9))
    (fact (asks-for-some persuader helping-children) (words "How much do you like to donate to the charity now?") (evidence E18))
    (fact (asks-about person the-charity) (words "Sure, I'd love to know more about them.") (evidence E3))
    (fact (asks-about person appropriate-amount) (words "what would an appropriate donation be?") (evidence E5)))
  (targets
    (target give-nothing (words "I'll donate $0") (evidence E19) (turn 20)))
  (statements
)
  (answer-with most-specific-chain))
