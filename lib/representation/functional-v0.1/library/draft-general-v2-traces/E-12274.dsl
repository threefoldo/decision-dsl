(decision trace-E-12274
  (uses draft-general-v2)
  (asks "all, a little, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for persuader donate-a-little) (words "Even a small donation right now would help so much!") (evidence turn-13))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets (target donate-a-little (words "I'll donate 10 cents") (evidence turn-14))))
