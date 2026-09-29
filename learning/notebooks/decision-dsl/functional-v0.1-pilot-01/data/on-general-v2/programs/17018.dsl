(decision donation-17018
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (contributes-regularly person global-health) (words "I usually donate to global health charities") (evidence E19))
    (fact (values person charity) (words "I prefer to diversify my charitable 'investments' as it were.") (evidence E18) (hypothesis "the words state a way of spreading gifts among charities, which presumes valuing charitable giving but does not state it as a goal"))
    (fact (values person global-health) (words "I usually donate to global health charities (like the Against Malaria Foundation)") (evidence E7) (hypothesis "the habit of giving to global health charities may reflect cost-effectiveness rather than valuing that goal as such"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "So donating $0.30 sounds reasonable.") (evidence E11))
    (target donate-a-little (words "Yep!") (evidence E20)))
  (answer-with most-specific-chain))
