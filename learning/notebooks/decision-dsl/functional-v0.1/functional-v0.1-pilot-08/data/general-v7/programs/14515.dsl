(decision donation-14515
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-about person persuader-gift) (words "So Steven are you going to donate today ?") (evidence E9))
    (fact (takes persuader donate-a-little) (words "I figure that half of my earnings would suffice.") (evidence E10))
    (fact (same-situation persuader person) (words "Sounds good to me I shall also") (evidence E13) (hypothesis "'I shall also' may only echo his plan; the words do not say his 'earnings' are the same task payment"))
    (fact (contributes-regularly person charity) (words "I often monthly really donate to a charity in the Gobi") (evidence E2))
    (fact (has-given-to person helping-children) (words "at one point did activly donated to Save The Children") (evidence E3))
    (fact (has-given-to person charity) (words "I was blessed to provid e 2 drinking wells for the Gobi desert") (evidence E18))
    (fact (values person helping-children) (words "I would love to see the children taken from the trafficking aspect and returned to the families.") (evidence E4))
    (fact (feels-duty person helping-children) (words "we are the voice of these precious children") (evidence E12))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "I shall also donate 1/2 of my earnings") (evidence E11) (turn 14)))
  (answer-with most-specific-chain))
