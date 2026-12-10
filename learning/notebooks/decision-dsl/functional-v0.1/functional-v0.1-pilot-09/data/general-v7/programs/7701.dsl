(decision donation-7701
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-about person where-children-are) (words "where are the children located?") (evidence E4))
    (fact (takes-task-as person role-play) (words "i know, i was just role playing. lol. this gets a bit silly now") (evidence E8) (hypothesis "'role playing' refers only to the cash question at turn 6; the persuadee does not take the task itself as role play and the pledge stands"))
    (fact (asks-about person how-to-pay) (words "where should i send the money? will you just take cash?") (evidence E7))
    (fact (asks-about person tax-records) (words "my second line was asking about my tax records but it cut me off and sent early. lol") (evidence E9))
    (fact (means-limited person money) (words "no one has posted all weekend and now its a holiday.") (evidence E12) (hypothesis "a remark about a slow work platform over a holiday, not about the person's means; then no fact"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-all (words "i can donate 2 dollars.") (evidence E6) (turn 4)))
  (answer-with most-specific-chain))
