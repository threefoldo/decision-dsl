(decision donation-3956
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (has-given-to person charity) (words "I have donated to several different charities. I have donated to March of Dimes, St Judes, Salvation Army, and a local no kill pet shelter.") (evidence E3))
    (fact (values person helping-children) (words "I like to help children in need because I can't imagine what the parents go through and I never know when something may happen close to home and I would want some type of help to get my family through a hard situation.") (evidence E6))
    (fact (moved-by-need person helping-children) (words "I could not imagine my children living like this and hate seeing other children living like that. I wish I could do more.") (evidence E15))
    (fact (moved-by-need person helping-children) (words "That is horrible. I would definitely donate if it helps save even one life.") (evidence E9))
    (fact (asks-for-some persuader helping-children) (words "What would you say to donating all or part of your income from this task?") (evidence E11))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "I definitely will be donating part of it for sure.") (evidence E12) (turn 14))
    (target donate-a-little (words "I would donate half so $1 would be good for a start.") (evidence E16) (turn 20)))
  (answer-with most-specific-chain))
