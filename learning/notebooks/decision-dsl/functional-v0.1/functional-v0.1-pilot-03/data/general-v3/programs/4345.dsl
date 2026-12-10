(decision donation-4345
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (doubts-effect person donate-all) (words "I'm afraid for me, their reputation is still bad. Sorry, no.") (evidence E15) (hypothesis "the objection may be to the charity's ethics and reputation rather than to whether a gift reaches the children"))
    (fact (doubts-effect person donate-a-little) (words "I'm afraid for me, their reputation is still bad. Sorry, no.") (evidence E15) (hypothesis "the objection may be to the charity's ethics and reputation rather than to whether a gift reaches the children"))
    (fact (has-given-to person charity) (words "I contributed to save the children back in the day before the scandal broke.") (evidence E14))
    (fact (contributes-regularly person helping-children) (words "No, there are other charities that do a much better job in my opinion that I already donate to, such as Compassion International and World Vision for international children's relief, and my local food shelter.") (evidence E10))
    (fact (says-covered person helping-children) (words "No, there are other charities that do a much better job in my opinion that I already donate to, such as Compassion International and World Vision for international children's relief, and my local food shelter.") (evidence E10) (hypothesis "they say the other charities do the job better, not that their existing giving already covers the need"))
    (fact (asks-for persuader donate-a-little) (words "Are you sure, you can do as little as 5 cents???") (evidence E12))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "No, there are other charities that do a much better job in my opinion that I already donate to, such as Compassion International and World Vision for international children's relief, and my local food shelter.") (evidence E10) (turn 12))
    (target give-nothing (words "I'm afraid for me, their reputation is still bad. Sorry, no.") (evidence E15) (turn 14)))
  (answer-with most-specific-chain))
