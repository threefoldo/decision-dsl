(decision donation-8220
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-about person founder) (words "Do you know who founded the organization?") (evidence E3))
    (fact (asks-about person programs) (words "Yeah, I would like to hear about the programs, what are some of them?") (evidence E8))
    (fact (asks-about person use-of-funds) (words "Okay one last question, where does the other 10% go, if 90% goes to the actual organization?") (evidence E13))
    (fact (values person helping-children) (words "I love that they are making a difference in the young generation.") (evidence E4))
    (fact (interested-in person helping-children) (words "I am interested in how I can help these children.") (evidence E5))
    (fact (worries-too-little person donate-a-little) (words "Yeah! I guess it is something, and thank you!") (evidence E17))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "I am going to give .50 out of my $2.") (evidence E15) (turn 18)))
  (answer-with most-specific-chain))
