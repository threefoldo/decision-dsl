;; PersuasionForGood conversation 1154 (process test 03). Facts from the wave-3 evidence matrix; hand-written.
(decision donation-1154
  (uses general-v1)
  (asks "After the conversation, does the persuadee donate part of the task payment, or give nothing?")
  (options
    (donate (costs task-pay) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (needed-for task-pay essentials) (words "Grinding it out to make all ends meet.") (evidence E6))
    (fact (contributes-regularly person charity) (words "I donate to other organizations on a yearly basis already.") (evidence E3))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "No thank you.") (evidence E2)))
  (answer-with most-specific-chain))
