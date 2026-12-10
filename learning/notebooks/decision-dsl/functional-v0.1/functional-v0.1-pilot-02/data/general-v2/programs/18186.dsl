(decision donation-18186
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (has-given-to person charity) (words "I do, I love helping out people in need or need something to help them get going.") (evidence E2) (hypothesis "'I do' may state regular giving (contributes-regularly person charity)"))
    (fact (values person helping-people-in-need) (words "I do, I love helping out people in need or need something to help them get going.") (evidence E2))
    (fact (values person helping-children) (words "I want to donate 1.50 to help the children get better lives.") (evidence E7))
    (fact (asks-for persuader donate-a-little) (words "Would you like to maybe donate 1.75 instead of 1.50?") (evidence E8) (hypothesis "1.75 is most of the $2, so the request may be closer to the whole payment than to a small part"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I want to donate 1.50 to help the children get better lives.") (evidence E7))
    (target donate-a-little (words "Hmm ya I can help .25 cents more.") (evidence E9)))
  (answer-with most-specific-chain))
