(decision donation-5987
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (has-given-to person charity) (words "I have in past times") (evidence E2))
    (fact (values person helping-children) (words "Vaccinations are important for children as well as education.") (evidence E10))
    (fact (moves-action-later person donate-all) (words "I'm sorry, but I do hope that I become more educated about it so that I can donate in the future.") (evidence E13))
    (fact (moves-action-later person donate-a-little) (words "I'm sorry, but I do hope that I become more educated about it so that I can donate in the future.") (evidence E13))
    (fact (asks-for persuader donate-a-little) (words "you can donate from 0.1 to 2$.") (evidence E11) (hypothesis "the range reaches $2, so the request may be for donate-all as well"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "I have never heard of that. I just can't donate to something I can't research online.") (evidence E12)))
  (answer-with most-specific-chain))
