(decision donation-17486
  (uses pfg-donation-v2)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (puts-first person making-money) (words "It's just better to make a little money.") (evidence E6))
    (fact (asks-about person what-the-charity-does) (words "Oh really?  I didn't know that.  Who is Save the Children?") (evidence E7))
    (fact (asks-about person whether-the-charity-is-vetted) (words "Are they vetted though?") (evidence E9))
    (fact (asks-about person whether-a-small-gift-counts) (words "Even just a small donation?") (evidence E11))
    (fact (small-is-enough persuader helping-children-abroad) (words "They stress that every donation no matter how small really counts. Lots of people decide to give just a little but it really adds up.") (evidence E12))
    (fact (asks-about person how-to-donate) (words "Cool.  So how do we do this?") (evidence E13))
    (fact (same-situation persuader person) (words "Pretty good, just working on Turking and grinding the HITs out heh.") (evidence E3)))
  (targets
    (target donate-a-little (words "Cool.  I think I'll donate the 30 cents I get with this HIT") (evidence E14) (turn 20)))
  (statements
    (approval (approves person helping-children-abroad) (words "Wow. That's something I could get behind.") (evidence E8)))
  (answer-with most-specific-chain))
