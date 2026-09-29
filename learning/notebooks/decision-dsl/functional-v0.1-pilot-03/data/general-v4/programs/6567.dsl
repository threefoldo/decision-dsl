(decision donation-6567
  (uses general-v4)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "Everything I could, if it was the right charity, I believe in helping needy children but don't like donating to charities that keep more of the proceeds than they donate.") (evidence E2))
    (fact (values person helping-children) (words "I really feel it's every able persons responsibility to help make sure that less fortunate children have the same resources and available opportunities as the more fortunate ones.") (evidence E6))
    (fact (believes-effective person donate-all) (words "I\\'ve heard good things about 'Save the Children'.") (evidence E4) (hypothesis "Having heard good things may be reputation only, not a belief that the gift achieves its purpose."))
    (fact (contributes-regularly person charity) (words "We like to donate through our church to various charities and they're always looking for something new.") (evidence E9) (hypothesis "Giving through church may be occasional, not regular."))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-all (words "I\\'d donate my whole $2 to them.") (evidence E5) (turn 6))
    (target donate-all (words "Sure, I am willing to donate the whole $2 to 'Save the Children'.") (evidence E8) (turn 10))
    (target donate-all (words "Anyway back to the 'Save the Children' charity I\\'ll definitely donate my $2 to them for sure.") (evidence E11) (turn 20)))
  (answer-with most-specific-chain))
