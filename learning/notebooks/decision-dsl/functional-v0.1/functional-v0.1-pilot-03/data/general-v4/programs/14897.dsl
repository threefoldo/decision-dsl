(decision donation-14897
  (uses general-v4)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-about person charity-results) (words "What kind of work have they done already to help?") (evidence E3))
    (fact (asks-about person kinds-of-help) (words "How were they helped? Was it helping them in regards to their home life? Education? Or something else") (evidence E5))
    (fact (believes-effective person donate-all) (words "Sounds like a good charity") (evidence E7) (hypothesis "'Sounds like a good charity' judges the charity, which may not extend to believing the gift achieves its purpose"))
    (fact (asks-for persuader donate-all) (words "do you think you could spare $2 today to help them continue their mission?") (evidence E8))
    (fact (pays-by person task-website) (words "through a website I trust.") (evidence E11))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-all (words "Yes I can") (evidence E9) (turn 14)))
  (answer-with most-specific-chain))
