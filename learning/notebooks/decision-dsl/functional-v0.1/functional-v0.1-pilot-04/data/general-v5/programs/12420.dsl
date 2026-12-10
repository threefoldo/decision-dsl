(decision donation-12420
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (has-given-to person helping-children) (words "childrens miracle network, make a wish and maybe a couple others I can't think of at the moment") (evidence E12))
    (fact (asks-for-some persuader helping-children-abroad) (words "My task is to persuade you to donate some or all of your earning from ythis hit") (evidence E2))
    (fact (asks-about person save-the-children) (words "Can you tell me more about save the children?") (evidence E7))
    (fact (values person helping-children) (words "I think it is important to protect our children no matter where they are from.") (evidence E10))
    (fact (gave-example persuader charity) (words "i_m gonna donate too, I really liked it BTW") (evidence E11) (hypothesis "'gonna donate' is a stated intention, not a gift already made"))
    (fact (interested-in person helping-children-abroad) (words "I will check it out. thanks for sharing.") (evidence E13) (hypothesis "'I will check it out' is only polite thanks for the link"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "I would like like to donate $1.00") (evidence E5) (turn 6))
    (target (one-of donate-all donate-a-little) (words "Sounds like a very important charity! Glad I could donate.") (evidence E9) (turn 10)))
  (answer-with most-specific-chain))
