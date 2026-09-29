(decision donation-15041
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (doubts-effect person donate-all) (words "Does it rewally help? is the aid getting through?") (evidence E6) (hypothesis "the persuader's answer (turn 15) may have settled the question, since the person did not ask again"))
    (fact (doubts-effect person donate-a-little) (words "Does it rewally help? is the aid getting through?") (evidence E6) (hypothesis "the persuader's answer (turn 15) may have settled the question, since the person did not ask again"))
    (fact (none-to-spare person money) (words "No, I deon't have enough money for charity") (evidence E10) (hypothesis "'not enough money for charity' may mean limited means that leave a little: (means-limited person money)"))
    (fact (has-given-to person charity) (words "I used to try ,but they spent more to get from me than what I gave, so no I just don't") (evidence E11))
    (fact (seldom-gives person charity) (words "I used to try ,but they spent more to get from me than what I gave, so no I just don't") (evidence E11))
    (fact (moved-by-need person helping-children) (words "We're not hearing aws much about Syria these days, it's still very bad though") (evidence E4) (hypothesis "'it's still very bad though' may be only a remark on the news, not being moved by the need"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
