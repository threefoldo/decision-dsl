(decision donation-18036
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (doubts-effect person donate-all) (words "Without time to do more research, I don't think I'll donate.") (evidence E9) (hypothesis "'research' may be about whether she trusts the charity in general rather than whether this gift achieves its purpose; either way she has no proof by the end"))
    (fact (doubts-effect person donate-a-little) (words "Without time to do more research, I don't think I'll donate.") (evidence E9) (hypothesis "as above: the research condition may concern trust in the charity rather than the effect of the gift"))
    (fact (asks-for persuader donate-a-little) (words "Not even 50 cents?") (evidence E10))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "Without time to do more research, I don't think I'll donate.") (evidence E9) (turn 22))
    (target give-nothing (words "No,") (evidence E12) (turn 24)))
  (answer-with most-specific-chain))
