(decision donation-11380
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (approves person save-the-children) (words "The organization sounds like a good one.") (evidence E6))
    (fact (interested-in person helping-children) (words "I think I would be interested in the child sponsorship.") (evidence E9) (hypothesis "the interest is in child sponsorship at about $1 a day, another form of giving than a part of the task payment, and may say nothing about these options"))
    (fact (takes-task-as person one-time-donation-by-card-or-paypal) (words "A one time donation would be best.") (evidence E12))
    (fact (pays-by person paypal) (words "Paypal is usually my choice.") (evidence E13))
    (fact (asks-about person charity-history) (words "How long has this charity been around?") (evidence E4))
    (fact (asks-about person areas-served) (words "Okay, where are the major areas you serve?") (evidence E18))
    (fact (leaves-undecided person) (words "I do have a few questions first.") (evidence E15) (hypothesis "the questions may be routine checking with the intention to give unchanged, the choice for the task simply never being asked"))
    (fact (asks-about person typical-donation) (words "What is a typical donation?") (evidence E7))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
