(decision donation-14535
  (uses general-v1)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (needed-for household-money essentials) (words "It is just really hard to donate when I have to think of my own family. Not easier to give money to other when I have bills that needs to come first and my own children to think about") (evidence E6) (hypothesis "the words are about their money in general; if they include the $2, this would be (needed-for task-pay essentials)"))
    (fact (puts-first person own-family) (words "I know it is our responsible, but again my family is first and for most and I don't have any to spare right now") (evidence E11))
    (fact (moves-action-later person donate-a-little) (words "I will thank you for telling me about it") (evidence E13) (hypothesis "'I will' may be only thanks for the information rather than a plan to donate later"))
    (fact (values person helping-children) (words "I'm looking for something that helps our children right here in America.") (evidence E3) (hypothesis "the words value helping children in America specifically; with the donation directable this may still count, but it is not helping children abroad in general"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "I would love to I just don't have it to spare today") (evidence E10))
    (target give-nothing (words "I know it is our responsible, but again my family is first and for most and I don't have any to spare right now") (evidence E11)))
  (answer-with most-specific-chain))
