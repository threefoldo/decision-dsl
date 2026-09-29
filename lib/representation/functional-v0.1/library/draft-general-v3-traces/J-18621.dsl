(decision donation-18621
  (uses draft-general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (puts-first person helping-children-at-home) (words "I don't like to hear about kids starving, but I would prefer to take care of kids in the U.S. first.") (evidence E6) (hypothesis "the persuader's reply (turn 9) may have set this preference aside by the end; it may also only have kept the amount small"))
    (fact (contributes-regularly person charity) (words "I do donate to charity already") (evidence E10) (hypothesis "'I do donate to charity already' may mean past gifts rather than regular giving (has-given-to)"))
    (fact (asks-for persuader donate-a-little) (words "A fraction of that amount can make a drastic change") (evidence E12) (hypothesis "the standing request may still be the opening 'all or some' (E2), which also admits donate-all"))
    (fact (committed-elsewhere person task-pay) (words "so I'm not sure how much I can afford to donate to them, if I decide to donate at all.") (evidence E11))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I will donate .50.") (evidence E18)))
  (answer-with most-specific-chain))
