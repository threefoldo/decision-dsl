(decision donation-19036
  (uses general-v4)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (has-given-to person charity) (words "At times, I do. It depends on the cause.") (evidence E4))
    (fact (asks-about person work-in-the-us) (words "Do they ever do work within the United States?") (evidence E6))
    (fact (values person community) (words "For the most part, it's true. We are community oriented.") (evidence E3) (hypothesis "the words describe Texans in general, agreed to in small talk, and may not state her own goal"))
    (fact (small-is-enough person helping-children) (words "Okay, that sounds like a novel idea.") (evidence E10) (hypothesis "'sounds like a novel idea' may be polite acknowledgement rather than belief that a small amount achieves the goal"))
    (fact (asks-for-some persuader helping-children) (words "You can choose from any amount from $0 to all your payment ($2).  How much would you like to donate to the charity now?") (evidence E11))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I would like to donate ten cents.") (evidence E12) (turn 20)))
  (answer-with most-specific-chain))
