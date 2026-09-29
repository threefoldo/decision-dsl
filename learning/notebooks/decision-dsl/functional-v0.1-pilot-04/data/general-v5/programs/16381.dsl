(decision donation-16381
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (needed-for task-pay essentials) (words "I don't have much money for myself either which is why I consider this to be my part time job.") (evidence E14) (hypothesis "the words say the task is taken on because money is short, not that the $2 itself goes to essentials; the fact may only be (keeps person task-pay)"))
    (fact (needed-for full-time-pay essentials) (words "I already work full-time to make ends meet.") (evidence E15))
    (fact (puts-first person other-charities) (words "there are other charities I'd like to donate to over this one.") (evidence E11))
    (fact (doubts-effect person donate-all) (words "I'd like to look into this charity more before I donate as well.") (evidence E18) (hypothesis "wanting to look into the charity may be ordinary interest before some later gift rather than a condition on this one"))
    (fact (doubts-effect person donate-a-little) (words "I'd like to look into this charity more before I donate as well.") (evidence E18))
    (fact (moved-by-need person helping-children) (words "that is very sad.") (evidence E17) (hypothesis "'that is very sad' may be a polite acknowledgement, with the same turn going straight back to the condition"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "I do not wish to donate.  I've been given no info about the charity.") (evidence E6) (turn 12))
    (target give-nothing (words "no, I do not wish to donate at this time.") (evidence E10) (turn 16)))
  (answer-with most-specific-chain))
