(decision donation-4345
  (uses general-v4)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (doubts-effect person donate-all) (words "for save the children, they were given a bad reputation back in the '90s due to their excessive spending on administration costs vs. program expenditures. It was quite the scandal and they became a watchword for bad charities.") (evidence E8) (hypothesis "The refusal may be an ethical objection to the charity (E13), not a doubt that the gift reaches the children."))
    (fact (doubts-effect person donate-a-little) (words "for save the children, they were given a bad reputation back in the '90s due to their excessive spending on administration costs vs. program expenditures. It was quite the scandal and they became a watchword for bad charities.") (evidence E8) (hypothesis "The refusal may be an ethical objection to the charity (E13), not a doubt that the gift reaches the children."))
    (fact (has-given-to person helping-children) (words "I contributed to save the children back in the day before the scandal broke.") (evidence E14))
    (fact (contributes-regularly person helping-children) (words "No, there are other charities that do a much better job in my opinion that I already donate to, such as Compassion International and World Vision for international children's relief, and my local food shelter.") (evidence E10))
    (fact (asks-for persuader donate-a-little) (words "Are you sure, you can do as little as 5 cents???") (evidence E12))
    (fact (asks-about person independent-rating) (words "Actually, their own website may be a biased barometer of their giving. Perhaps a link to an organization or other agency that rates major charities would be more helpful.") (evidence E17))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "No, there are other charities that do a much better job in my opinion that I already donate to, such as Compassion International and World Vision for international children's relief, and my local food shelter.") (evidence E10) (turn 12))
    (target give-nothing (words "I'm afraid for me, their reputation is still bad. Sorry, no.") (evidence E15) (turn 14)))
  (answer-with most-specific-chain))
