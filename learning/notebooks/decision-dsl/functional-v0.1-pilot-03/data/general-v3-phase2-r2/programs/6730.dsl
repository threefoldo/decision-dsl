(decision donation-6730
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "well how can we possibly help in that?") (evidence E3) (hypothesis "a question about how to help, not a statement that the person cares about the goal"))
    (fact (asks-for-some persuader helping-children) (words "You can choose any amount from $0 to all your payment ($2)") (evidence E8))
    (fact (offers-to-match persuader) (words "i would be matching your donation by also contributing 50 cents") (evidence E11))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "well I'll gladly give 50 cents to aid in feeding hungry children") (evidence E9) (turn 14))
    (target donate-a-little (words "sound great 50 cents it is, great chatting with ya") (evidence E12) (turn 20)))
  (answer-with most-specific-chain))
