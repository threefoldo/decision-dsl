(decision donation-5907
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (keeps person money) (words "I guess I'm always just trying to save for my own family.") (evidence E9) (hypothesis "saving for the family only commits part of the money elsewhere, (committed-elsewhere person money), which limits the amount but leaves a small part free"))
    (fact (asks-about person persuader-giving) (words "Do you donate to them?") (evidence E6))
    (fact (gave-example persuader helping-children) (words "I do donate to them and I plan on donating half of my payment today to them.") (evidence E7))
    (fact (considers person donate-all) (words "Oh great.  Maybe I will consider it.") (evidence E8))
    (fact (considers person donate-a-little) (words "Oh great.  Maybe I will consider it.") (evidence E8))
    (fact (leaves-undecided person) (words "Oh great.  Maybe I will consider it.") (evidence E8))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
