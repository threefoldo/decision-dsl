(decision trace-B-14535
  (uses draft-general-v2)
  (asks "all, a little, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (none-to-spare person task-pay) (words "I don't have any to spare right now") (evidence turn-16) (hypothesis "the money meant is household money, not the task payment"))
    (fact (values person helping-children) (words "That sounds really good and all") (evidence turn-8))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets (target give-nothing (words "I would love to I just don't have it to spare today") (evidence turn-14))))
