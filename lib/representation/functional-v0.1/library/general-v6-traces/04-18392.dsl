(decision donation-18392
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (committed-elsewhere person task-pay) (words "Honestly everthing I make here goes into my son's college fund.") (evidence E7) (hypothesis "the words say everything earned goes to the college fund, not a part; read strictly it is (keeps person task-pay), which would withhold even a small part"))
    (fact (approves person helping-children-abroad) (words "I did look at the website. looks like a really good cause.") (evidence E9))
    (fact (interested-in person helping-children-abroad) (words "Yes I am interested.  Do you have a website?") (evidence E3))
    (fact (asks-about person usual-donation-amount) (words "I am going to look at it really quick.  How much do people usually donate?") (evidence E4))
    (fact (asks-for persuader donate-all) (words "Would you be able to donate $2 directly to those children?") (evidence E17))
    (fact (rejects person five-dollar-request) (words "Pretty sure I can only donate up to $2") (evidence E6))
    (fact (asks-about person us-border-children-program) (words "Do you know if my donation can specifically go to their US program that help border children?") (evidence E16) (hypothesis "the question may state a requirement that the gift go to children in the US, which the option abroad lacks: (requires person domestic)"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target donate-a-little (words "I am only comfortable with giving 50 cents right now.") (evidence E12) (turn 12))
    (target donate-a-little (words "I will give 50 cents today and look into a fundraiser with my church group.") (evidence E18) (turn 18)))
  (answer-with most-specific-chain))
