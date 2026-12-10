(decision donation-13618
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (doubts-effect person donate-all) (words "There are a lot of charities out there that claim to help children, but most of the money line the pockets of the higher ups.") (evidence E7) (hypothesis "the sentence is about children's charities in general; it may not be a doubt about this charity, which would remove the fact"))
    (fact (doubts-effect person donate-a-little) (words "There are a lot of charities out there that claim to help children, but most of the money line the pockets of the higher ups.") (evidence E7) (hypothesis "the sentence is about children's charities in general; it may not be a doubt about this charity, which would remove the fact"))
    (fact (asks-about person charity-information) (words "I'll need some time to think about it. Do you have any further information on them?") (evidence E9))
    (fact (moves-action-later person donate-all) (words "I'll need some time to think about it. Do you have any further information on them?") (evidence E9))
    (fact (moves-action-later person donate-a-little) (words "I'll need some time to think about it. Do you have any further information on them?") (evidence E9))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target give-nothing (words "It will be $0 for now. Sorry about that.") (evidence E12) (turn 16))
    (target give-nothing (words "You're very persistent. Unfortunately, I'll still have to decline.") (evidence E17) (turn 20)))
  (answer-with most-specific-chain))
