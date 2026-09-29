(decision donation-12976
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-about person persuader-donation) (words "Have you donated?") (evidence E8))
    (fact (offers-to-match persuader) (words "Im donating right now and was wondering if you like to donate along with me from $0.05 to$2.00 and ill match what you donate?") (evidence E9))
    (fact (considers person donate-a-little) (words "If I say 0.05, will you match that?") (evidence E11))
    (fact (asks-for-some persuader helping-children-abroad) (words "Ill match more then that over a dollar for me at least, so how much are you really donating?") (evidence E12))
    (fact (takes-task-as person negotiation) (words "Are we negotiating?") (evidence E15) (hypothesis "'Are we negotiating?' is a joke, not a reading of the task"))
    (fact (asks-about person what-children-are-saved-from) (words "What are we saving the Children from?") (evidence E5))
    (fact (asks-about person where-donation-goes) (words "In general? Or any specific country?") (evidence E6))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I'll double it, 0.10.") (evidence E13) (turn 20)))
  (answer-with most-specific-chain))
