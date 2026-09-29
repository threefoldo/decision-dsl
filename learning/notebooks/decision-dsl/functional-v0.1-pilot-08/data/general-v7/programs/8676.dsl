(decision donation-8676
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (seldom-gives person charity) (words "I have always been reluctant in donating to such foundations, due to many corruptions in this industry.") (evidence E8) (hypothesis "reluctance is an attitude toward such foundations, not a statement of how often the person gives; then no seldom-gives fact"))
    (fact (requires person free-of-corruption) (words "I would be willing to volunteer, but I will not give hard earned money to something that would go against my beliefs against corporate corruption.") (evidence E15))
    (fact (doubts-effect person donate-all) (words "I believe a good majority of these foundations make false claims.") (evidence E14))
    (fact (doubts-effect person donate-a-little) (words "I believe a good majority of these foundations make false claims.") (evidence E14))
    (fact (rejects person audited-figures) (words "I appreciate the conversation and all the statistics you have given me, however") (evidence E16) (hypothesis "the figures were appreciated, not rejected, and simply did not bear on a doubt about foundations as a class; then no rejects fact"))
    (fact (asks-about person how-children-helped) (words "How specifically will these children be helped?") (evidence E3))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target give-nothing (words "I appreciate the conversation and all the statistics you have given me, however, I will not be donating to said foundation.") (evidence E13) (turn 20)))
  (answer-with most-specific-chain))
