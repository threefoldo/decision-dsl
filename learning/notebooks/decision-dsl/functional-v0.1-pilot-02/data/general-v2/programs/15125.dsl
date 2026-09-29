(decision donation-15125
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for persuader donate-a-little) (words "I was hoping you would be interested in donating a small amount of .10 to help a child that will never have the same opportunities as us?") (evidence E4) (hypothesis "the last ask (turn 13) named no amount; the 10-cent request may have been replaced by an open one"))
    (fact (spare-only person small-part) (words "I can manage that for children.") (evidence E7) (hypothesis "'I can manage that' may say only that this amount is manageable, not that more is not"))
    (fact (contributes-regularly person animal-charities) (words "I am very active with animal charities. I find that fullfilling.") (evidence E8) (hypothesis "her animal giving may limit what goes to this charity, or only describe how she sees herself"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "Yes, I will donate 10 cents.") (evidence E6))
    (target donate-a-little (words "I will donate 10 cents.") (evidence E11)))
  (answer-with most-specific-chain))
