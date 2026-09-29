(decision donation-20203
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for-some persuader helping-children) (words "I want you to save some children. Could you do that for me?") (evidence E2))
    (fact (rejects person persuader-account-of-charity) (words "I guess not, since there is no Morton in the leadership team") (evidence E14))
    (fact (gave-example persuader charity) (words "I've still got a conscience.") (evidence E16) (hypothesis "'I've still got a conscience' answers 'will you donate yourself' only by implication; it may not state that the persuader gives"))
    (fact (small-is-enough person helping-children) (words "A little help can really make a big difference.") (evidence E18) (hypothesis "a general remark about help that may have no bearing on the amount given here"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "sure i can") (evidence E3) (turn 2))
    (target (one-of donate-all donate-a-little) (words "I will donate at the end of the task anyway.") (evidence E11) (turn 14))
    (target (one-of donate-all donate-a-little) (words "That is really good, I will donate too.") (evidence E17) (turn 20)))
  (answer-with most-specific-chain))
