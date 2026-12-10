(decision donation-12274
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "It sounds like a really good cause.") (evidence E11) (hypothesis "praise after committing, from politeness, not a goal the person holds"))
    (fact (asks-for persuader donate-a-little) (words "Even a small donation right now would help so much!") (evidence E8))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "I would rather keep my full task payment but I will consider donating online.") (evidence E5))
    (target donate-a-little (words "I'll donate 10 cents") (evidence E9)))
  (answer-with most-specific-chain))
