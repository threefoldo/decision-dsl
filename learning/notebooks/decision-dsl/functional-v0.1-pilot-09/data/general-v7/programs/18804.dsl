(decision donation-18804
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (contributes-regularly person charity) (words "Every year, St Jude / Humane Society / and Wounded Warriors") (evidence E7))
    (fact (committed-elsewhere person giving-money) (words "Or it could take away from the ones I currently sponsor.") (evidence E11))
    (fact (rejects person add-a-fourth-charity) (words "Or it could take away from the ones I currently sponsor.") (evidence E11))
    (fact (requires person domestic) (words "we have a lot of people in need right here in the United States though.") (evidence E4) (hypothesis "a remark that there is need at home too, not a requirement that the gift stay in the country"))
    (fact (contributes-regularly person helping-children) (words "I understand, but St Jude is for the kids as well.") (evidence E13))
    (fact (says-covered person helping-children) (words "I understand, but St Jude is for the kids as well.") (evidence E13))
    (fact (rejects person need-greater-abroad-claim) (words "I think if you are suffering, truly suffering, then I don't think that person cares what country they are from.") (evidence E5))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target give-nothing (words "I think I would like to continue donating to the three charities of my choice.") (evidence E9) (turn 14))
    (target give-nothing (words "I'm going to help Americans, my people.") (evidence E15) (turn 20)))
  (answer-with most-specific-chain))
