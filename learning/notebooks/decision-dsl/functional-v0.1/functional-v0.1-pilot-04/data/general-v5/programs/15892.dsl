(decision donation-15892
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (moved-by-need person helping-children) (words "yes so sad i know") (evidence E4))
    (fact (asks-for-some persuader helping-children) (words "HOW MUCH DO YOU DONATE THEM.") (evidence E9) (hypothesis "turn 11 may only ask the persuadee to confirm the $2 named at turn 9, which would leave (asks-for persuader donate-all) as the standing request"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "ok i will do") (evidence E6) (turn 8))
    (target donate-all (words "ok i will do") (evidence E8) (turn 10))
    (target donate-all (words "ok i 2") (evidence E10) (turn 12)))
  (answer-with most-specific-chain))
