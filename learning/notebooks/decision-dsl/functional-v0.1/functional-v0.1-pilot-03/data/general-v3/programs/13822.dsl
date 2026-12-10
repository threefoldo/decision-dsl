(decision donation-13822
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "Of course.") (evidence E3) (hypothesis "'Of course.' may be polite assent to the persuader's question rather than a stated value"))
    (fact (puts-first person doctors-without-borders) (words "I explicitly agree that Doctors Without Borders is what we've decided on.") (evidence E14) (hypothesis "agreeing on the partner's favourite may be closing a joint task, not her own preference among recipients"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
