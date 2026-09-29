(decision donation-16423
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (moved-by-need person helping-children) (words "That is terrible. Are there any charities that work in that area?") (evidence E3))
    (fact (approves person helping-children-abroad) (words "I know! What a worthwhile cause!") (evidence E6) (hypothesis "'What a worthwhile cause!' may state that the person values the goal: (values person helping-children-abroad)"))
    (fact (values person helping-children) (words "It feels good to make a difference if only for one child") (evidence E9))
    (fact (asks-for-some persuader charity) (words "You could donate anywhere from 0 to 2.00 if you want!  How much do you want to donate?") (evidence E14))
    (fact (interested-in person charity) (words "I may donate something!!") (evidence E13))
    (fact (leaves-undecided person) (words "I am not sure") (evidence E15))
    (fact (considers person donate-a-little) (words "I may donate something!!") (evidence E13) (hypothesis "'something' may be only vague, with no amount in mind"))
    (fact (gave-example persuader charity) (words "I think I'm going to donate about $2.00 right now!") (evidence E10))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
