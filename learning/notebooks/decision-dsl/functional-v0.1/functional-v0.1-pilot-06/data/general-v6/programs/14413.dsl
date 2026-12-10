(decision donation-14413
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (small-is-enough persuader helping-children) (words "For 20 cents you can feed a child for 6 months and increase their likelihood of exceeding at school by 99%") (evidence E3))
    (fact (believes-effective person donate-a-little) (words "I have researched this charity and am glad to be a part of donating my task money to help them") (evidence E5) (hypothesis "familiarity with the charity and gladness to give, without a stated belief that the gift achieves what it is for"))
    (fact (values person helping-people-in-need) (words "100%, I am on board for assisting everyone in need") (evidence E10))
    (fact (asks-for-some persuader helping-children) (words "How much would you like to donate at this time?") (evidence E11))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "I am willing to give 20 cents of my task for saving the children") (evidence E4) (turn 4))
    (target donate-a-little (words "20 cent at this time, I am also sending the site to other mturkers") (evidence E12) (turn 16))
    (target donate-a-little (words "ok, I appreciate your time") (evidence E15) (turn 18)))
  (answer-with most-specific-chain))
