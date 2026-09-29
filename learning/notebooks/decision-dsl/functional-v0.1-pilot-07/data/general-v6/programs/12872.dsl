(decision donation-12872
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (has-given-to person local-charities) (words "Yes, he donated to local organizations") (evidence E3))
    (fact (asks-for persuader donate-a-little) (words "Are you willing to donate a small portion of your payment now?") (evidence E13))
    (fact (gave-example persuader helping-children) (words "I would donate as well.") (evidence E12))
    (fact (asks-about person persuader-gift) (words "Your donations, how much?") (evidence E17))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "Yes, I would like") (evidence E14) (turn 18))
    (target donate-a-little (words "1.20 of my payment") (evidence E15) (turn 20)))
  (answer-with most-specific-chain))
