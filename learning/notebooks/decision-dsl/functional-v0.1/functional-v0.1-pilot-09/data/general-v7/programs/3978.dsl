(decision donation-3978
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (moves-action-later person donate-all) (words "not currently, you?") (evidence E3) (hypothesis "'not currently' was only a holding answer until the recipient was known (E6); once the charity was named it no longer defers the gift, and there is no fact"))
    (fact (moves-action-later person donate-a-little) (words "not currently, you?") (evidence E3) (hypothesis "'not currently' was only a holding answer until the recipient was known (E6); once the charity was named it no longer defers the gift, and there is no fact"))
    (fact (needed-for task-pay essentials) (words "I am new to this and do it to earn extra money for living expenses") (evidence E4) (hypothesis "'extra money' is a supplement to other income, so the payment is not needed for living expenses and there is no fact"))
    (fact (approves person helping-children-abroad) (words "oh wow, that sounds worthwhile.") (evidence E8))
    (fact (asks-about person persuader-amount) (words "How much are you donating?") (evidence E9))
    (fact (gave-example persuader helping-children) (words "I donated $0.50 and $1 before, I will be donating almost same amount this time too.") (evidence E10))
    (fact (small-is-enough person helping-children) (words "and lots of little amounts add up to big amounts as well") (evidence E14) (hypothesis "the persuadee only agrees with the persuader's remark and states no belief of their own about what a small gift achieves"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
