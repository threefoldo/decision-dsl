(decision donation-4650
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (none-to-spare person own-money) (words "No, I honestly don't have any money.") (evidence E6) (hypothesis "the words may include the task payment: (none-to-spare person task-pay)"))
    (fact (has-given-to person charity) (words "I've done that before on other tasks.") (evidence E13))
    (fact (values person helping-children) (words "I do feel bad there are starving kids in this world") (evidence E10) (hypothesis "feeling bad may be sympathy without making helping children a goal of theirs"))
    (fact (asks-for persuader donate-a-little) (words "if you are willing to give even a few cents from your task payment, I'm sure the charity would be appreciative.") (evidence E12))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "No, I honestly don't have any money.") (evidence E6))
    (target donate-a-little (words "So if my reward amount on this hit is .30 cents, just give 'Save the Children' this .30 cents, and we will call this task complete.") (evidence E14)))
  (answer-with most-specific-chain))
