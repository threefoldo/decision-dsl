(decision donation-18352
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-the-united-states) (words "i heavily support organizations that help our own united states.") (evidence E5))
    (fact (approves person disaster-relief-in-texas) (words "wow I'm heappy to hear that. It's wild the devastation that hurricanes do.") (evidence E7))
    (fact (committed-elsewhere person charity-budget) (words "My charitable donations budget is small because I do a great deal of donating to animal organizations.") (evidence E10))
    (fact (contributes-regularly person helping-animals) (words "My charitable donations budget is small because I do a great deal of donating to animal organizations.") (evidence E10))
    (fact (values person italian-greyhound-rescue) (words "I love the italian greyhound rescue.") (evidence E11))
    (fact (values person helping-animals) (words "the snamils need our help just as much as the children do.") (evidence E12))
    (fact (values person charity) (words "I like to donate my time in addition to money. charitable giving is a good thing to do.") (evidence E14))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "i would be willing to donate 10 cents.") (evidence E9) (turn 12)))
  (answer-with most-specific-chain))
