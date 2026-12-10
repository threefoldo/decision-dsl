(decision donation-9995
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (has-given-to person helping-people-in-need) (words "I too like to donate clothes a d other items to those in need.") (evidence E3))
    (fact (contributes-regularly person helping-children) (words "I donate to a ministry that helps children in India with HIV/AIDS for their well being, food, housing, and medicine.") (evidence E10))
    (fact (values person helping-children) (words "we need to do all we can to make it better for them and better than we were given it.") (evidence E12))
    (fact (contributes-regularly person child-sponsorship) (words "It is nice to get personal letter from the kid I personally sponsor, it makes it so real to see the impact and how they grow up via photos.") (evidence E11))
    (fact (leaves-undecided person) (words "I hope you have a great day and continue in your donation views.") (evidence E13))
    (fact (values person helping-others) (words "It brings me joy to know I made a difference in someone else's life than my own.") (evidence E6))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
