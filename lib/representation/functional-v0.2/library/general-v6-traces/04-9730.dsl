(decision donation-9730
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (none-to-spare person money) (words "I would like to help but am poor") (evidence E9) (hypothesis "'am poor' may mean only low income in general, not that nothing can be spared; the words do not tie it to the task payment"))
    (fact (moved-by-need person helping-children) (words "Yes i agree that children need our help") (evidence E3) (hypothesis "agreeing that children need help may be only a polite reply, not being moved"))
    (fact (interested-in person helping-children) (words "I would like to help but am poor") (evidence E9))
    (fact (asks-about person effect-of-gift) (words "what do you think 4 dollars could do for the children") (evidence E5))
    (fact (asks-about person who-is-helped) (words "who gets the help?") (evidence E7))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target give-nothing (words "yeah I wish I could give money.") (evidence E11) (turn 18)))
  (answer-with most-specific-chain))
