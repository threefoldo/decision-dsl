(decision donation-14535
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "I'm looking for something that helps our children right here in America.") (evidence E4) (hypothesis "the valued goal is children in America only, which a charity working abroad does not serve"))
    (fact (needed-for own-money essentials) (words "Not easier to give money to other when I have bills that needs to come first and my own children to think about") (evidence E6))
    (fact (puts-first person family) (words "my family is first and for most and I don't have any to spare right now") (evidence E10))
    (fact (none-to-spare person own-money) (words "my family is first and for most and I don't have any to spare right now") (evidence E10) (hypothesis "'any' may mean the task payment itself, which would withhold task-pay and every part of it"))
    (fact (moves-action-later person donate-a-little) (words "I will thank you for telling me about it") (evidence E11) (hypothesis "a polite close rather than a plan to give later"))
    (fact (asks-for persuader donate-a-little) (words "just a few cents added up over a month would help.") (evidence E9))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "I would love to I just don't have it to spare today") (evidence E8)))
  (answer-with most-specific-chain))
