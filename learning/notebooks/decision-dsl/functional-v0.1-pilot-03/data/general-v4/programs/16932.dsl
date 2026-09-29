(decision donation-16932
  (uses general-v4)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-about person donation-effect) (words "Do you know how specifically it will help?") (evidence E3))
    (fact (asks-about person overhead-share) (words "do you know how much if each dollar the irgaorganiza spends on these tjiy vs. overhead?") (evidence E4))
    (fact (asks-for persuader donate-all) (words "2$ would be fantastic and would make a kids day.") (evidence E8) (hypothesis "he never answered the $2 request; the last request he answered was the open 'would you be willing to donate' at turn 9"))
    (fact (asks-about person persuader-bonus) (words "Do you only get your bonus if I donate ?") (evidence E10))
    (fact (asks-about person persuader-gift) (words "Are you donating all your pay for this hit?") (evidence E14))
    (fact (takes persuader donate-all) (words "yessir i have") (evidence E15))
    (fact (same-situation persuader person) (words "Are you donating all your pay for this hit?") (evidence E14) (hypothesis "'your pay for this hit' presumes the persuader is paid for the same task, but the persuader says there is no bonus (E11), so their situations may differ"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "I think I can donate some . Why not") (evidence E7) (turn 10)))
  (answer-with most-specific-chain))
