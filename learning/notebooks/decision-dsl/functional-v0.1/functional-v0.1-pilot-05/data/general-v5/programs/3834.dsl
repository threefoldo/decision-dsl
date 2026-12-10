(decision donation-3834
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for persuader donate-a-little) (words "Would you care to donate $1?") (evidence E6) (hypothesis "$1 is half of the $2 payment, so the request may not be for a small part"))
    (fact (values person helping-children) (words "I think it's a good cause.") (evidence E8) (hypothesis "'a good cause' may judge this charity good without stating it as the person's own goal"))
    (fact (has-given-to person helping-children) (words "I have made donations to other children's charities though.") (evidence E5) (hypothesis "the past gifts to other children's charities may be background only, with no part in this choice"))
    (fact (asks-about person where-the-charity-works) (words "What countries do they work in primarily?") (evidence E10))
    (fact (asks-about person work-with-refugees) (words "Do they work with refugees?") (evidence E11))
    (fact (asks-about person children-helped) (words "approximately how many kids were helped last year?") (evidence E17) (hypothesis "asked after committing: curiosity only, not a question before deciding"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I would be happy to donate $1.") (evidence E7) (turn 6))
    (target (one-of donate-all donate-a-little) (words "I'd like to hear more about some specific projects but I'll donate anyway.") (evidence E9) (turn 6)))
  (answer-with most-specific-chain))
