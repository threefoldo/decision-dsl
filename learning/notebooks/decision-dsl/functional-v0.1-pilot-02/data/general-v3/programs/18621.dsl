(decision donation-18621
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (puts-first person helping-children-at-home) (words "I don't like to hear about kids starving, but I would prefer to take care of kids in the U.S. first.") (evidence E6))
    (fact (contributes-regularly person charity) (words "I do donate to charity already") (evidence E10))
    (fact (committed-elsewhere person task-pay) (words "so I'm not sure how much I can afford to donate to them, if I decide to donate at all.") (evidence E11) (hypothesis "her own money in general rather than the $2 payment; then the resource is her-money and task-pay is untouched"))
    (fact (small-is-enough person helping-children) (words "That's crazy that a small amount like that can make such a difference.") (evidence E15))
    (fact (believes-effective person donate-a-little) (words "That's crazy that a small amount like that can make such a difference.") (evidence E15) (hypothesis "she is only remarking on the figure ($.77 a day), not stating that her own small gift would work"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "Okay I will make a donation.") (evidence E16) (turn 18))
    (target donate-a-little (words "I will donate .50.") (evidence E18) (turn 20)))
  (answer-with most-specific-chain))
