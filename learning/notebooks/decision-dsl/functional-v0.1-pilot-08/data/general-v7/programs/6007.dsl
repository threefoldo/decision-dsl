(decision donation-6007
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-about person us-programs) (words "So do they do anything for kids in the US or just other countries?") (evidence E4))
    (fact (values person helping-children) (words "Well that is good to hear. I like helping all children, but the ones close to home are most important to me.") (evidence E6))
    (fact (believes-effective person donate-a-little) (words "Sounds like they do a lot of good. Thank you for telling me about them.") (evidence E7))
    (fact (believes-effective person donate-all) (words "Sounds like they do a lot of good. Thank you for telling me about them.") (evidence E7))
    (fact (spare-only person small-part) (words "Yes I will donation. I could probably spare 20 cents.") (evidence E9) (hypothesis "a token amount chosen without any need for the rest of the money; then no spare-only fact"))
    (fact (asks-about person persuader-gift) (words "Will you be making a donation today?") (evidence E10))
    (fact (gave-example persuader helping-children) (words "I plan on donating $1 to this charity.") (evidence E11))
    (fact (approves person persuader-gift) (words "Wow that is really generous of you. You are a good person.") (evidence E12))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "Yes I will donation. I could probably spare 20 cents.") (evidence E9) (turn 14)))
  (answer-with most-specific-chain))
