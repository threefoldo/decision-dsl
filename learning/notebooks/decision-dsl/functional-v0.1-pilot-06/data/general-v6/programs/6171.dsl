(decision donation-6171
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "Yes that is fine. I love to be a part of helping a child in need.") (evidence E11))
    (fact (asks-for persuader donate-a-little) (words "That will be deducted directly from your payment. Is that okay with you?") (evidence E10) (hypothesis "turn 21 only confirms the person's own offer of $1 rather than asking for it; then the standing request is turn 19's 'all or part' (asks-for-some persuader helping-children)"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "I sure will. I can donate $1 if that is all right.") (evidence E9) (turn 20)))
  (answer-with most-specific-chain))
