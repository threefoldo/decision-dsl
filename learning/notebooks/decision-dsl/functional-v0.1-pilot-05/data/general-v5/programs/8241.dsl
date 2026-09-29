(decision donation-8241
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for persuader donate-a-little) (words "Wouldn't you like to give just $0.50 to this cause? It can provide paper and pencils to a child for school.") (evidence E12))
    (fact (believes-effective person donate-a-little) (words "I think they will do the right thing with the money they receive") (evidence E18) (hypothesis "stated after the choice; it may be trust in the charity in general rather than in this gift"))
    (fact (contributes-regularly person animal-welfare) (words "I usually donate to animal shelters") (evidence E10))
    (fact (has-given-to person charity) (words "yes, that is true I do that often at stores") (evidence E11) (hypothesis "rounding up at stores is another way of giving, and may be only conversation here"))
    (fact (moved-by-need person helping-children) (words "I feel compelled to help out") (evidence E17) (hypothesis "'compelled to help out' may be a sense of obligation after the persuader's push rather than being moved by the need"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I will donate .50 cents") (evidence E16) (turn 18)))
  (answer-with most-specific-chain))
