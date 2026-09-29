(decision donation-14189
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (moved-by-need person helping-children) (words "Very heartbreaking stuff goes on around this world.") (evidence E11))
    (fact (interested-in person helping-children) (words "yes, i think i may.") (evidence E14) (hypothesis "'yes, i think i may' is a committed choice to donate with no amount stated"))
    (fact (moved-by-need person helping-children) (words "i would def feel guilty too if i didnt after this chat we just had") (evidence E18))
    (fact (asks-for-some persuader helping-children) (words "I guess I'd feel kind of guilty if I didn't. How much would you be willing to give?") (evidence E16))
    (fact (needed-for task-pay own-children) (words "yes! very true") (evidence E5) (hypothesis "agreement in small talk, saying nothing about what this payment is needed for"))
    (fact (asks-about person persuader-gift) (words "how about you?") (evidence E15))
    (fact (gave-example persuader helping-children) (words "I guess I'm going to say that I'll donate the whole thing.") (evidence E20))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
