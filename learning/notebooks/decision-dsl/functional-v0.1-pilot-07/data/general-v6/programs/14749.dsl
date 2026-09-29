(decision donation-14749
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (moves-action-later person donate-all) (words "I might consider it when I make annual donations. I do all my donating then, when I've decided on charities and amounts") (evidence E6))
    (fact (moves-action-later person donate-a-little) (words "I might consider it when I make annual donations. I do all my donating then, when I've decided on charities and amounts") (evidence E6))
    (fact (needed-for task-pay essentials) (words "and I need the money right now.") (evidence E15) (hypothesis "needing the money right now may mean none of it is to spare: (none-to-spare person task-pay), which would also withhold the small part"))
    (fact (values person lgbt-rights) (words "I try to support LGBT rights, so I gave a little to the Trevor Project.") (evidence E8))
    (fact (has-given-to person lgbt-youth-support) (words "I try to support LGBT rights, so I gave a little to the Trevor Project.") (evidence E8))
    (fact (moved-by-need person lgbt-youth-support) (words "I'm gay myself so it's a little self-serving, but I do worry about very young people in less supportive environments.") (evidence E11))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target give-nothing (words "I've decided not to make any donation here because I will carefully plan it all out at the end of the year.") (evidence E13) (turn 20)))
  (answer-with most-specific-chain))
