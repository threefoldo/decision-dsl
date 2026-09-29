(decision donation-16506
  (uses general-v4)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (believes-effective person donate-all) (words "sounds like a worthy donation") (evidence E6) (hypothesis "'worthy donation' may mean deserving support rather than achieving its purpose; and her later 'this is a joke' (E13) may withdraw the judgment"))
    (fact (believes-effective person donate-a-little) (words "sounds like a worthy donation") (evidence E6) (hypothesis "as for donate-all"))
    (fact (has-given-to person charity) (words "once in awhile, not regularly") (evidence E5))
    (fact (asks-for persuader donate-a-little) (words "do you want to donate 1 dollar") (evidence E7) (hypothesis "$1 is half of the $2 and may not count as a small part; and she answered it only with a question"))
    (fact (asks-about person charity-purpose) (words "what is the charity about") (evidence E8))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
