(decision donation-7762
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-for persuader donate-a-little) (words "Would you like to donate $1 today") (evidence E10) (hypothesis "$1 is half of the $2 payment and may not count as a small part; then the request is for an amount none of the options is"))
    (fact (asks-about person money-division) (words "how would my dollar be divided if I was to donate? like which amount will go where can I choose?") (evidence E7))
    (fact (approves person child-sponsorship) (words "that sounds like a good idea could i get to write to the child or talk to them?") (evidence E9))
    (fact (asks-about person contact-with-child) (words "that sounds like a good idea could i get to write to the child or talk to them?") (evidence E9))
    (fact (asks-about person charity-history) (words "i need more information like how long have they been helping children and  which parts of the US do they help?") (evidence E5))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "i would probably liek to donate less than that maybe about 25 cents since I am not familiar with the organization.") (evidence E11) (turn 14)))
  (answer-with most-specific-chain))
