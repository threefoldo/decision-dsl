(decision donation-17403
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-about person children-problems) (words "What kind of issues are these children facing?") (evidence E3))
    (fact (asks-about person charity-age) (words "How old is 'Save the Children'?") (evidence E5))
    (fact (asks-about person use-of-funds) (words "Does Save the Children do all the work in these countries or do they allocate funds to other organizations with similar platforms that are located within these countries?") (evidence E6))
    (fact (asks-about person charity-countries) (words "How many countries is Save the Children located in?") (evidence E8))
    (fact (rejects person request-for-one-dollar) (words "No thank you :)") (evidence E14))
    (fact (asks-for persuader donate-a-little) (words "Would you be interested in increasing to $0.51?") (evidence E15))
    (fact (asks-about person tax-deduction) (words "Ah you answered my next question!") (evidence E10) (hypothesis "the question answered was about the countries or the use of funds, not tax"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I'll do $0.50") (evidence E12) (turn 16))
    (target donate-a-little (words "Make it $0.55") (evidence E16) (turn 20)))
  (answer-with most-specific-chain))
