(decision donation-16118
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (none-to-spare person task-pay) (words "No. I can't afford to give part of my earnings to charity.") (evidence E7) (hypothesis "'my earnings' may mean the person's earnings in general rather than this payment: (none-to-spare person money)"))
    (fact (means-limited person money) (words "That is why I'm working on turks. I am a full time teacher and I need extra income.") (evidence E10))
    (fact (committed-elsewhere person money) (words "I have a sister and brother who are struggling and I often give them money.") (evidence E9))
    (fact (doubts-effect person donate-all) (words "It sounds familiar, but I'm not a hundred percent sure if it is a legit charity.") (evidence E5))
    (fact (doubts-effect person donate-a-little) (words "It sounds familiar, but I'm not a hundred percent sure if it is a legit charity.") (evidence E5))
    (fact (takes-task-as person joint-donation-agreement) (words "It says we need to make a donation agreement") (evidence E3) (hypothesis "the person may only be reading the instructions correctly, still taking the decision posed"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target give-nothing (words "No. I can't afford to give part of my earnings to charity.") (evidence E7) (turn 12))
    (target give-nothing (words "I'm not and if you're not then we should both agree not donate and move one with the survey.") (evidence E12) (turn 26)))
  (answer-with most-specific-chain))
