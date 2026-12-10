(decision donation-9266
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person charity) (words "Any organization who promotes rights for those who don't have the platform to speak up is a wonderful charity.") (evidence E5) (hypothesis "the praise may be of rights-promoting organizations in general rather than a goal the person values: (approves person helping-children-abroad)"))
    (fact (moved-by-need person helping-children) (words "It makes you look at your own children (if you have any) and think if that was them how would I cope?") (evidence E10) (hypothesis "the turn may be only agreement with the persuader's appeal, not being moved by the children's need"))
    (fact (asks-for persuader donate-a-little) (words "Did you know that you can donate a little to the charity today?") (evidence E12) (hypothesis "turn 15 widens the request to any amount, which would be (asks-for-some persuader helping-children-abroad)"))
    (fact (asks-about person how-to-donate) (words "How do I do that?") (evidence E14))
    (fact (puts-first person own-children) (words "It's the reason I go to work everyday. To make sure that they have all that they need, and more than I ever had.") (evidence E11) (hypothesis "the sentence may only deepen identification with children in need, not set a priority for the person's money"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-all (words "I would like to give 100% of the task payment.") (evidence E15) (turn 16))
    (target donate-all (words "Awesome. I will do that.") (evidence E16) (turn 18)))
  (answer-with most-specific-chain))
