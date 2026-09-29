(decision donation-19821
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "it is very nice. how much you donate") (evidence E6) (hypothesis "'it is very nice' may be politeness toward the description rather than valuing the goal"))
    (fact (asks-for-some persuader charity) (words "I donate 50 dollars last year. Will you donate?") (evidence E7))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "yes i will plan to donate") (evidence E8) (turn 12))
    (target (one-of donate-all donate-a-little) (words "i plan donate 30$") (evidence E9) (turn 14)))
  (answer-with most-specific-chain))
