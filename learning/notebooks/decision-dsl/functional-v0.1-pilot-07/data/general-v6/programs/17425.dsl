(decision donation-17425
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for-some persuader helping-children-abroad) (words "How much would you consider giving? Your donation will be directly deducted from your task payment. You can choose any amount from $0 to all your payment ($2).") (evidence E2))
    (fact (approves person charity-us-work) (words "It's nice that they also focus on US problems, not just overseas.") (evidence E8))
    (fact (contributes-regularly person local-charities) (words "When I can. I usually give to local charities; you know, the tin can at the register.") (evidence E5))
    (fact (approves person collection-procedure) (words "Sounds like a good idea to me.") (evidence E12))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "I'll give half my payment, $1.") (evidence E11) (turn 14)))
  (answer-with most-specific-chain))
