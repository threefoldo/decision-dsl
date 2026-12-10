(decision donation-12036
  (uses general-v1)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "I believe in donating to St Jude's Childrens hospital.") (evidence E2) (hypothesis "the belief may be only in giving to St Jude's hospital, i.e. (values person st-judes-hospital), which gives no reason here"))
    (fact (puts-first person developing-own-country) (words "I'm more concerned about developing my own country though.") (evidence E7) (hypothesis "'more concerned' may rank concern without putting it first in any decision about giving"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I'd like to donate 10 cents.") (evidence E12)))
  (answer-with most-specific-chain))
