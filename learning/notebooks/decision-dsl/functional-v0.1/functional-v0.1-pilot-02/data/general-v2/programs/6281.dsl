(decision donation-6281
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (spare-only person small-part) (words "I know but $1 is what I will do") (evidence E20) (hypothesis "'$1 is what I will do' may be a stopping point under pressure rather than a statement that only that part is free; $1 is half the payment, so 'small' is a stretch"))
    (fact (asks-for persuader donate-all) (words "$2 will make you so happy because you will say, I make a difference to those kids that need my $2.") (evidence E15))
    (fact (contributes-regularly person charity) (words "I give to many other organizations such as MS, healthy kids, etc") (evidence E17) (hypothesis "her other giving may be only a justification for stopping, not a standing contribution that shapes this gift"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "ok, ok, I will give $1.") (evidence E13))
    (target donate-a-little (words "I will do a $1.") (evidence E16))
    (target donate-a-little (words "I know but $1 is what I will do") (evidence E20)))
  (answer-with most-specific-chain))
