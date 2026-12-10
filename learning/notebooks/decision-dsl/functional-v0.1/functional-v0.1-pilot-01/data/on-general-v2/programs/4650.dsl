(decision donation-4650
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (needed-for own-money essentials) (words "Very rarely do I spend money on unnecessary things, money is that tight.") (evidence E10) (hypothesis "the tightness may extend to the task pay, which would make task-pay not free and rule out both donation options"))
    (fact (values person helping-children) (words "I do feel bad there are starving kids in this world, but until my situation changes, there is nothing I can do for them or anyone else.") (evidence E11) (hypothesis "feeling bad about starving kids may be sympathy, not a goal she values acting on"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "No, I honestly don't have any money.") (evidence E7))
    (target donate-a-little (words "So if my reward amount on this hit is .30 cents, just give 'Save the Children' this .30 cents, and we will call this task complete.") (evidence E14)))
  (answer-with most-specific-chain))
