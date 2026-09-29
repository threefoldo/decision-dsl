(decision trace-A-18473
  (uses draft-general-v2)
  (asks "all, a little, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (spare-only person small-part) (words "I have some spare money, albeit its not much") (evidence turn-8))
    (fact (values person helping-children) (words "anything to help the children right?") (evidence turn-8))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets (target donate-a-little (words "I could go up to a dollar.") (evidence turn-12))))
