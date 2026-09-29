(decision trace-D-18852
  (uses draft-general-v2)
  (asks "all, a little, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (doubts-effect person donate-all) (words "i am concerned proceeds would not be going to the appropriate place") (evidence turn-10))
    (fact (doubts-effect person donate-a-little) (words "i am concerned proceeds would not be going to the appropriate place") (evidence turn-10))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets (target give-nothing (words "for today, it would be $0, for the reasons discussed.") (evidence turn-20))))
