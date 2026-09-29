(decision donation-3731
  (uses draft-general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "I am willing to donate because I have a six-year-old and a baby boy due in 3 months.") (evidence E3) (hypothesis "her willingness comes from gratitude for her own children's lot, not from valuing help to children as a goal"))
    (fact (small-is-enough person helping-children) (words "I can make it $0.75 to help out this cause.") (evidence E16) (hypothesis "she raised the amount above thirty cents, so she may not believe a small amount is enough; the raise may come from guilt or the meal-out comparison"))
    (fact (asks-for persuader donate-a-little) (words "You only need to donate part of your payment to them and can make the different to them.") (evidence E2))
    (fact (moved-by-need person helping-children) (words "I feel guilty knowing how others in other countries are less fortunate.") (evidence E10))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I can make it $0.75 to help out this cause.") (evidence E16) (turn 18))
    (target donate-a-little (words "Ok. I am going to donate $0.75 to Save The Children.") (evidence E18) (turn 20)))
  (answer-with most-specific-chain))
