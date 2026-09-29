(decision donation-8880
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (doubts-effect person donate-all) (words "I'm not willing to give to organizations that have top heavy costs.") (evidence E6) (hypothesis "the words may state a general policy about top-heavy charities without a claim about this one"))
    (fact (doubts-effect person donate-a-little) (words "I'm not willing to give to organizations that have top heavy costs.") (evidence E6) (hypothesis "the words may state a general policy about top-heavy charities without a claim about this one"))
    (fact (has-given-to person charity) (words "I'm very generous with my donations") (evidence E5))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "nope") (evidence E4))
    (target give-nothing (words "No, I have my preferred charities and they are not on my list") (evidence E8)))
  (answer-with most-specific-chain))
