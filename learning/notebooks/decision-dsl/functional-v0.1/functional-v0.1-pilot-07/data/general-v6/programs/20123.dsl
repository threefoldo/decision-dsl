(decision donation-20123
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person equal-chances-for-children) (words "Every child should have the same opportunities in life, but unfortunately that doesn't happen.") (evidence E4))
    (fact (moved-by-need person helping-children) (words "That commercial makes me so sad!") (evidence E6))
    (fact (asks-for persuader donate-a-little) (words "Even just a few cents would help them. Don't your think?") (evidence E7) (hypothesis "turn 9 may be a claim that a few cents help rather than a new request; then the standing request is the open one at turn 3, (asks-for-some persuader helping-children-abroad)"))
    (fact (small-is-enough person helping-children) (words "I like to think that if a bunch of people give just a little, it can add up to do a lot of good.") (evidence E8) (hypothesis "the belief may be only that many small gifts together do good, not that a small gift achieves the goal; then this is not a fact"))
    (fact (none-to-spare person money) (words "I'm doing it now because I'm broke until I get my first paycheck from a new job I'm starting tomorrow.") (evidence E13) (hypothesis "'broke' may mean short of money rather than having none to spare, since the person still gave $0.05; then this is not a fact and only the need for the pay stands"))
    (fact (needed-for task-pay essentials) (words "I don't enjoy it that much, only out of necessity.") (evidence E14))
    (fact (gave-example persuader helping-children) (words "Awesome! Thank you for helping them. I will be doing the same thing.") (evidence E10))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "I can give $0.05, and hopefully more in the future.") (evidence E9) (turn 10)))
  (answer-with most-specific-chain))
