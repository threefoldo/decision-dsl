(decision donation-6281
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (spare-only person small-part) (words "I may be willing to donate some of my payment.") (evidence E4) (hypothesis "'some of my payment' says what she chooses to give, not that only a part of the payment is free to spend"))
    (fact (asks-for persuader donate-all) (words "$2 will make you so happy because you will say, I make a difference to those kids that need my $2.") (evidence E15) (hypothesis "the emergency appeal at turn 19 replaced it with an open request for more, with no amount"))
    (fact (contributes-regularly person charity) (words "I give to many other organizations such as MS, healthy kids, etc") (evidence E17) (hypothesis "her other giving is a budget that leaves only part of this payment free (committed-elsewhere), or only a justification for stopping"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "Ok, I will give 25 cents today.") (evidence E8) (turn 12))
    (target donate-a-little (words "ok, i will do 50 cents, but no more") (evidence E11) (turn 14))
    (target donate-a-little (words "ok, ok, I will give $1.") (evidence E13) (turn 16))
    (target donate-a-little (words "I will do a $1.") (evidence E16) (turn 18))
    (target donate-a-little (words "I know but $1 is what I will do") (evidence E20) (turn 20)))
  (answer-with most-specific-chain))
