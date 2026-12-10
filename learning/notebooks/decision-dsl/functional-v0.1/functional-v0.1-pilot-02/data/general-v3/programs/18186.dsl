(decision donation-18186
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (has-given-to person charity) (words "I do, I love helping out people in need or need something to help them get going.") (evidence E2) (hypothesis "'I do' may mean she gives regularly (contributes-regularly)"))
    (fact (values person helping-people-in-need) (words "I do, I love helping out people in need or need something to help them get going.") (evidence E2))
    (fact (values person helping-children) (words "I want to donate 1.50 to help the children get better lives.") (evidence E7))
    (fact (asks-for persuader donate-a-little) (words "Would you like to maybe donate 1.75 instead of 1.50?") (evidence E8) (hypothesis "$1.75 is most of the payment, which the option set cannot tell apart from a small part"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "That all sounds wonderful, I would love to donate to that.") (evidence E5) (turn 8))
    (target donate-a-little (words "I want to donate 1.50 to help the children get better lives.") (evidence E7) (turn 10))
    (target donate-a-little (words "Hmm ya I can help .25 cents more.") (evidence E9) (turn 14)))
  (answer-with most-specific-chain))
