(decision donation-18036
  (uses general-v4)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (doubts-effect person donate-all) (words "No, I like to completely research any causes I donate to.") (evidence E11) (hypothesis "the research rule may concern the charity's trustworthiness in general rather than whether the gift achieves its purpose"))
    (fact (doubts-effect person donate-a-little) (words "No, I like to completely research any causes I donate to.") (evidence E11) (hypothesis "the research rule may concern the charity's trustworthiness in general rather than whether the gift achieves its purpose"))
    (fact (asks-for persuader donate-a-little) (words "Not even 50 cents?") (evidence E10))
    (fact (asks-about person share-reaching-children) (words "How much of the donation goes directly to the children?") (evidence E5))
    (fact (asks-about person what-the-charity-does) (words "Can you tell me about it?") (evidence E3))
    (fact (asks-about person crisis-response) (words "So they are a crisis response organization?") (evidence E4))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "No,") (evidence E12) (turn 24)))
  (answer-with most-specific-chain))
