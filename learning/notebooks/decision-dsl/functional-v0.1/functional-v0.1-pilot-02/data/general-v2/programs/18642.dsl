(decision donation-18642
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (needed-for task-pay essentials) (words "if I can not afford it then why should I take food from my childrens mouths and put it into another's.") (evidence E5) (hypothesis "the words are conditional ('if I can not afford it'); she may be stating a principle rather than that this $2 is needed to feed her children, and by turn 10 (E17) it no longer held"))
    (fact (has-given-to person helping-children) (words "Yes I have and I have given money to them and the St Jude's fund for children and Childrens miracle network") (evidence E20))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-all (words "I shall donate my full $2.00 bonus and not to make myself feel good but to play down my competitor that is you!") (evidence E15)))
  (answer-with most-specific-chain))
