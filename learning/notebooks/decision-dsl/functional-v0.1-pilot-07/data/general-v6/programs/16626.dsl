(decision donation-16626
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (has-given-to person own-sick-child) (words "donating money to them") (evidence E5) (hypothesis "the sick child overseas may be a tease or test of the persuader rather than a real circumstance; then there is no such gift and no fact"))
    (fact (asks-for-some persuader helping-children) (words "It would be best to donate to a specialized organization to allocate the funds in a proper, efficient way so all children can get the maximum benefit from the money.") (evidence E11) (hypothesis "turn 15 may be an argument for pooled giving rather than a request; then this is not a fact"))
    (fact (asks-about person how-to-give) (words "how do we do that") (evidence E12))
    (fact (gave-example persuader helping-children) (words "All of it") (evidence E15))
    (fact (asks-about person amount-to-give) (words "how much should i give?") (evidence E16))
    (fact (asks-for persuader donate-all) (words "I would give all you have. It woul dbe easy for you to get it back but for the children, this would be huge") (evidence E17) (hypothesis "the persuadee never answered this request, since the conversation ends on it; if only an answered request counts, the standing request is the open one at turn 15 and this is not a fact"))
    (fact (leaves-undecided person) (words "how much should i give?") (evidence E16))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
