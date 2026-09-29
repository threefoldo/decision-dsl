(decision donation-8960
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-about person overhead-costs) (words "For every dollar I donate, what would be the overhead administrative costs?") (evidence E9))
    (fact (doubts-effect person donate-all) (words "I don't donate to causes if I don't know specifics about them.") (evidence E12) (hypothesis "(requires person known-specifics): the condition is on the person knowing the cause, not on doubting that the gift works"))
    (fact (doubts-effect person donate-a-little) (words "I don't donate to causes if I don't know specifics about them.") (evidence E12))
    (fact (requires person local) (words "I have local charities that I know a lot more about and I can directly see their programs in action.") (evidence E15))
    (fact (requires person programs-seen-directly) (words "I have local charities that I know a lot more about and I can directly see their programs in action.") (evidence E15))
    (fact (moved-by-need person helping-children) (words "I worry about both poor children and poor adults not having food.") (evidence E4))
    (fact (moved-by-need person helping-elderly) (words "An elderly man or woman who is too poor to afford food.") (evidence E6))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target give-nothing (words "No thank you.") (evidence E14) (turn 20)))
  (answer-with most-specific-chain))
