(decision donation-15556
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (committed-elsewhere person own-money) (words "I'm trying to save for my cats surgery") (evidence E8) (hypothesis "the saving for the surgery may include the task payment; the fact would then be (committed-elsewhere person task-pay)"))
    (fact (spare-only person small-part) (words "yes, I would donate what I could may not be much but every cent helps right?") (evidence E5) (hypothesis "'may not be much' may be modesty about the amount, not a statement that only a small part is free to spend"))
    (fact (values person helping-children) (words "Those are great causes the children are who need the most help I think besides animals anyway") (evidence E4))
    (fact (moved-by-need person disaster-relief) (words "I wish I could do more really I feel so horrible for all the people who have lost everything in the recent natural disasters") (evidence E10))
    (fact (worries-too-little person donate-a-little) (words "I wish I could do more really I feel so horrible for all the people who have lost everything in the recent natural disasters") (evidence E10))
    (fact (doubts-effect person donate-all) (words "if what they say is true and it all goes to kids ( you never know now days)") (evidence E12) (hypothesis "the doubt 'if what they say is true and it all goes to kids' may cover any gift, the 0.05 included, or be an aside that did no work"))
    (fact (puts-first person disaster-relief-at-home) (words "If I had my choice I would start with donating towards the natural disasters like in Texas") (evidence E13) (hypothesis "the persuader said Save the Children works in Texas too, so the preference may count for this gift rather than against it"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I'm sorry if it doesn't sound like much but I could donate 0.05") (evidence E7) (turn 12)))
  (answer-with most-specific-chain))
