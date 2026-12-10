(decision donation-8424
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (none-to-spare person money) (words "I can't afford it.") (evidence E16) (hypothesis "a polite reason given for a refusal made on other grounds, not a statement that the person has no money to spare"))
    (fact (values person helping-children) (words "Of course! They should not be punished for messes we adults make.") (evidence E5))
    (fact (asks-about person which-charity) (words "What charity would I be donating to?") (evidence E13))
    (fact (rejects person education-as-remedy) (words "literacy does little to stop the bomb flattening the houses in your village. Immediate concerns must be met first.") (evidence E8) (hypothesis "engagement with the topic that does not reject the persuader's case"))
    (fact (asks-for-some persuader helping-children) (words "How much do you like to donate to the charity now? Your donation will be directly deducted from your task payment. You can choose any amount from $0 to all your payment ($2).") (evidence E12))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target give-nothing (words "No thanks.") (evidence E15) (turn 24)))
  (answer-with most-specific-chain))
