(decision donation-12036
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "I believe in donating to St Jude's Childrens hospital.") (evidence E2))
    (fact (puts-first person developing-own-country) (words "I'm more concerned about developing my own country though.") (evidence E7) (hypothesis "a general concern, not a priority over this donation"))
    (fact (spare-only person small-part) (words "I can't afford more than 10 cents.") (evidence E15) (hypothesis "a polite refusal of the larger amounts rather than a statement of what is free to spend"))
    (fact (asks-for persuader donate-a-little) (words "How about 50 cents?") (evidence E14))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I'd like to donate 10 cents.") (evidence E11)))
  (answer-with most-specific-chain))
