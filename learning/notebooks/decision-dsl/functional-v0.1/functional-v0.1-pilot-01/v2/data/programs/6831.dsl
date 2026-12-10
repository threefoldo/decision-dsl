(decision donation-6831
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "It really is horrible to think about - I'm glad there are organizations and people looking out for them") (evidence E7) (hypothesis "gladness that others look out for the children may be approval without making it the person's own goal"))
    (fact (has-given-to person charity) (words "When the Syrian crisis was really heating up I remember giving to a campaign to help the families over there.") (evidence E8))
    (fact (values person doing-good) (words "Gotta put the goodness into the universe where and when we can") (evidence E6))
    (fact (asks-for persuader donate-a-little) (words "agreeing to pitch in just a little bit to help the cause.") (evidence E10))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "No problem at all!") (evidence E11)))
  (answer-with most-specific-chain))
