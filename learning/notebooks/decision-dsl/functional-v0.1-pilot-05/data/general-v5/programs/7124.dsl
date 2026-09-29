(decision donation-7124
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (has-given-to person als-research) (words "because I just did a donation to ALS yesterday") (evidence E6))
    (fact (none-to-spare person task-pay) (words "just that I'm spent out right now") (evidence E11) (hypothesis "'spent out' speaks of the person's money in general; the $2 payment might still be treated as free"))
    (fact (approves person helping-children-abroad) (words "I'm sure they are very good") (evidence E10))
    (fact (asks-for persuader donate-a-little) (words "Could you even spare 10 cents, less then you would spend on a can of coke?") (evidence E13))
    (fact (rejects person soda-comparison) (words "I don't drink soda can't afford it just water") (evidence E14))
    (fact (moves-action-later person donate-a-little) (words "maybe another time.") (evidence E7) (hypothesis "'maybe another time' may be a polite way to close the request, not a deferral"))
    (fact (moves-action-later person donate-all) (words "maybe another time.") (evidence E7) (hypothesis "'maybe another time' may be a polite way to close the request, not a deferral"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "Not at this time") (evidence E5) (turn 10))
    (target give-nothing (words "but not today thank you") (evidence E15) (turn 16)))
  (answer-with most-specific-chain))
