(decision donation-8780
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (has-given-to person helping-children) (words "I have donated to this charity through HITs, but never on their wesbite") (evidence E2))
    (fact (moved-by-need person helping-children) (words "I do not have any children but I have soft heart for them") (evidence E4) (hypothesis "a general fondness for children rather than being moved by their need: (values person helping-children)"))
    (fact (interested-in person charity) (words "I would like to donate $1. I would like to help an international charity") (evidence E8))
    (fact (asks-for-some persuader helping-children) (words "You can choose any amount from $0 to all your payment ($2).") (evidence E7))
    (fact (small-is-enough person helping-children) (words "every little help can make a big difference actually") (evidence E9) (hypothesis "only that small gifts add up, not that a small amount is enough; then (believes-effective person donate-a-little) instead"))
    (fact (asks-about person the-charity) (words "Sure , why not? I would like to know more about them") (evidence E6))
    (fact (asks-about person corporate-partners) (words "is there any big company cooperating with them?") (evidence E10))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "Sure , why not? I would like to know more about them") (evidence E6) (turn 8))
    (target donate-a-little (words "I would like to donate $1. I would like to help an international charity") (evidence E8) (turn 10)))
  (answer-with most-specific-chain))
