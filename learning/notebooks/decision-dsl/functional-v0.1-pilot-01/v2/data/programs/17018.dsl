(decision donation-17018
  (uses general-v2)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (contributes-regularly person charity) (words "I usually donate to global health charities (like the Against Malaria Foundation) because it's highly cost effective.") (evidence E5) (hypothesis "the words name global health charities; if the kind is global-health-charity rather than charity in general, nothing links it to this option"))
    (fact (asks-for persuader donate-a-little) (words "So I am supposed to persuade you to donate all thirty of your cents to a charity called Save the Children") (evidence E2) (hypothesis "the persuader calls thirty cents 'all' of the pay, so the request may be meant as donate-all under that misunderstanding"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "So donating $0.30 sounds reasonable.") (evidence E8))
    (target donate-a-little (words "Yep!") (evidence E14)))
  (answer-with most-specific-chain))
