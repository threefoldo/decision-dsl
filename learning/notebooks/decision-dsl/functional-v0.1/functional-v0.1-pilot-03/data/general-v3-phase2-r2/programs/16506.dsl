(decision donation-16506
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (believes-effective person donate-a-little) (words "sounds like a worthy donation") (evidence E6) (hypothesis "'sounds like a worthy donation' was said before any detail and may be superseded by 'this is a joke' at the end"))
    (fact (has-given-to person charity) (words "once in awhile, not regularly") (evidence E5))
    (fact (asks-for persuader donate-a-little) (words "do you want to donate 1 dollar") (evidence E7) (hypothesis "$1 is half of the $2 and may not count as the small part"))
    (fact (doubts-effect person donate-all) (words "well  now i know this is a joke") (evidence E13) (hypothesis "'this is a joke' may be about the persuader's descriptions only, with the real charity still seen as worthy"))
    (fact (doubts-effect person donate-a-little) (words "well  now i know this is a joke") (evidence E13) (hypothesis "'this is a joke' may be about the persuader's descriptions only, with the real charity still seen as worthy"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
