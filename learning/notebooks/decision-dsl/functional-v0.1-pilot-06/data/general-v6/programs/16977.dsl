(decision donation-16977
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (approves person save-the-children) (words "Yeah its a fantastic organization that works with children") (evidence E3))
    (fact (values person helping-children) (words "It's definitely for a good cause") (evidence E9) (hypothesis "agreement with the persuader's praise of the charity, not a statement that the person values the goal"))
    (fact (asks-for-some persuader helping-children) (words "Would you be willing to donate some of you earning from today's task to them?") (evidence E4))
    (fact (approves person save-the-children) (words "They are always prepared to help even before an event such as a hurricane happens.") (evidence E11))
    (fact (asks-about person charity-founder) (words "did you know who founded the organization?") (evidence E12))
    (fact (approves person save-the-children) (words "That is one heck of an achievement.") (evidence E13))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "Yeah, i would b willing to donate $1 dollar to Save the Children charity.") (evidence E5) (turn 8))
    (target donate-a-little (words "Ok! I will donate a dollar to the organization at the end of the task") (evidence E7) (turn 10)))
  (answer-with most-specific-chain))
