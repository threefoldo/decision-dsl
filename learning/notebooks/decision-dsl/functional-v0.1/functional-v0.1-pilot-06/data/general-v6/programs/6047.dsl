(decision donation-6047
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-about person share-lost-to-administration) (words "How much of my donation is actually used for children and how much is lost to administrative costs?") (evidence E7))
    (fact (asks-about person services-provided) (words "What does this organisation provide? Is it legal services, or direct medical, educational, and safety products and services?") (evidence E9))
    (fact (asks-for-some persuader helping-children) (words "I hope that through our conversations and your research that you have made the decision to make a donation.") (evidence E18))
    (fact (approves person save-the-children) (words "That sounds like a worthwhile endeavor.") (evidence E4))
    (fact (approves person low-overhead) (words "I am pleasantly surprised that they are able to do this without more overhead.") (evidence E14))
    (fact (believes-effective person donate-all) (words "I am convinced they are a positive force in the world and contribute greatly to the elevation of the the human condition across the globe.") (evidence E19))
    (fact (believes-effective person donate-a-little) (words "I am convinced they are a positive force in the world and contribute greatly to the elevation of the the human condition across the globe.") (evidence E19))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-all (words "I am very happy to contribute the full 2 dollar donation to help them with their mission.") (evidence E20) (turn 20)))
  (answer-with most-specific-chain))
