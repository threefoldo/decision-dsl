(decision donation-7990
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (keeps person task-pay) (words "I think i'd rather keep my payment for this task") (evidence E5))
    (fact (needed-for task-pay own-use) (words "i could use it as well though") (evidence E7))
    (fact (rejects person responsibility-for-children) (words "not havig children myself, i don't feel particularly resposible for them") (evidence E8))
    (fact (approves person helping-people-in-need) (words "everyone needs a little help now and then, unforseen circumstances and such, life throws you a curve ball every now and again") (evidence E11))
    (fact (asks-for persuader donate-a-little) (words "Are You Sure a couple cents wont hurt") (evidence E13))
    (fact (moves-action-later person donate-all) (words "Sorry, maybe next time") (evidence E19) (hypothesis "'maybe next time' is a polite close to the conversation, not a gift moved to a later occasion"))
    (fact (moves-action-later person donate-a-little) (words "Sorry, maybe next time") (evidence E19) (hypothesis "'maybe next time' is a polite close to the conversation, not a gift moved to a later occasion"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target give-nothing (words "I'm not interested in donating though") (evidence E12) (turn 14))
    (target give-nothing (words "Sorry, I do not want to donate at this time.") (evidence E17) (turn 16)))
  (answer-with most-specific-chain))
