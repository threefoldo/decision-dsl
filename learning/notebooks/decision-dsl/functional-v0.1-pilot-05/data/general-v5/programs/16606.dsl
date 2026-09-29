(decision donation-16606
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (moved-by-need person helping-children) (words "True, for reasons that we can easily correct") (evidence E3) (hypothesis "'True, for reasons that we can easily correct' may be agreement with a claim, not being moved by the need"))
    (fact (values person clean-water-for-kids) (words "clean, fresh water is a huge issue in many underdeveloped countries") (evidence E4))
    (fact (takes-task-as person promoting-other-water-charities) (words "are these charities that you might be interested in donating to?") (evidence E7) (hypothesis "asking the persuader about the persuadee's own charities may be conversation, not a misreading of the task; the later 'i'll donate' would then be about Save the Children"))
    (fact (pays-by person money) (words "i can only donate money to them as my family life doesn't give me the time necessary to help in other ways.") (evidence E9))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "that's a good amount so i'll donate.") (evidence E14) (turn 20)))
  (answer-with most-specific-chain))
