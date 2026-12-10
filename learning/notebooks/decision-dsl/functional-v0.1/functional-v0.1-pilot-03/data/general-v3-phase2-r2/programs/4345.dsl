(decision donation-4345
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (doubts-effect person donate-all) (words "for save the children, they were given a bad reputation back in the '90s due to their excessive spending on administration costs vs. program expenditures. It was quite the scandal and they became a watchword for bad charities.") (evidence E8) (hypothesis "the objection is that the charity is unethical, not a doubt that the gift would reach the children"))
    (fact (doubts-effect person donate-a-little) (words "for save the children, they were given a bad reputation back in the '90s due to their excessive spending on administration costs vs. program expenditures. It was quite the scandal and they became a watchword for bad charities.") (evidence E8) (hypothesis "the objection is that the charity is unethical, not a doubt that the gift would reach the children"))
    (fact (has-given-to person helping-children) (words "I contributed to save the children back in the day before the scandal broke.") (evidence E14))
    (fact (contributes-regularly person helping-children) (words "No, there are other charities that do a much better job in my opinion that I already donate to, such as Compassion International and World Vision for international children's relief, and my local food shelter.") (evidence E10))
    (fact (says-covered person helping-children) (words "No, there are other charities that do a much better job in my opinion that I already donate to, such as Compassion International and World Vision for international children's relief, and my local food shelter.") (evidence E10) (hypothesis "the words say the other charities do the job better, not that the person's giving already covers the need"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "I'm afraid for me, their reputation is still bad. Sorry, no.") (evidence E15) (turn 14)))
  (answer-with most-specific-chain))
