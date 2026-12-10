(decision donation-18036
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (doubts-effect person donate-all) (words "Without time to do more research, I don't think I'll donate.") (evidence E9) (hypothesis "the words state a rule of researching causes first, with no time to do it; this may be a condition on giving rather than doubt that the gift achieves its goal"))
    (fact (doubts-effect person donate-a-little) (words "No, I like to completely research any causes I donate to.") (evidence E11) (hypothesis "as for donate-all: 'I like to completely research any causes I donate to' may be a personal procedure rather than doubt of effect"))
    (fact (asks-for persuader donate-a-little) (words "Not even 50 cents?") (evidence E10))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "Without time to do more research, I don't think I'll donate.") (evidence E9) (turn 22))
    (target give-nothing (words "No,") (evidence E12) (turn 24)))
  (answer-with most-specific-chain))
