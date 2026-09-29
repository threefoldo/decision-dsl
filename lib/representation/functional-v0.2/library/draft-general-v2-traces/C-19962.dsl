(decision trace-C-19962
  (uses draft-general-v2)
  (asks "all, a little, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (contributes-regularly person helping-children) (words "i donate that charity") (evidence turn-8))
    (fact (has-given-to person helping-children) (words "yes i donated") (evidence turn-16))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets (target donate-all (words "i will like to donate 50$") (evidence turn-18))))
