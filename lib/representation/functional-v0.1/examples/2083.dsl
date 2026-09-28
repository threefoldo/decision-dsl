;; PersuasionForGood conversation 2083 (process test 03). Hand-written from the conversation.
(decision donation-2083
  (uses general-v1)
  (asks "After the conversation, does the persuadee donate part of the task payment, or give nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (needed-for task-pay essentials) (words "if I wasn't living paycheck to paycheck I would not be doing them.") (evidence turn-6))
    (fact (puts-first person own-country) (words "it should be helping our own") (evidence turn-4))
    (fact (values person helping-children) (words "Your right, but every little bit helps!") (evidence turn-7))
    (fact (same-situation persuader person) (words "I'm in the same boat.  I need the money too.") (evidence persuader))
    (fact (takes persuader donate-a-little) (words "Despite all, I will donating a dollar.") (evidence persuader))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world)))
  (targets
    (target donate-a-little (words "I will donate .12") (evidence turn-9)))
  (answer-with most-specific-chain))
