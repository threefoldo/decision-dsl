(decision donation-6898
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (none-to-spare person task-pay) (words "I am barely able to pay for my own rent.") (evidence E7) (hypothesis "the words speak of the person's money for rent in general; they are tied to the $2 only because they answer why the person chose not to donate"))
    (fact (puts-first person own-needs) (words "That is completely true.") (evidence E10) (hypothesis "'That is completely true' may be polite agreement with the persuader rather than the person's own stance"))
    (fact (approves person persuader-gives-instead) (words "That is acceptable.") (evidence E5) (hypothesis "'That is acceptable' may be politeness only and did no work"))
    (fact (asks-about person persuader-bonus) (words "If I don't choose to give you won't receive any bonus for 30 cents HIT that takes 20 minutes to do?") (evidence E17))
    (fact (considers person donate-a-little) (words "if it gives me the option to share some of my bonus I will share some with you.") (evidence E19) (hypothesis "the 'share some of my bonus with you' is meant for the persuader, not the charity, and depends on such an option existing"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target give-nothing (words "I would not like to donate.") (evidence E3) (turn 2)))
  (answer-with most-specific-chain))
