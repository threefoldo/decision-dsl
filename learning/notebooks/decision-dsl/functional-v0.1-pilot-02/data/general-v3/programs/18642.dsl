(decision donation-18642
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (needed-for household-money essentials) (words "if I can not afford it then why should I take food from my childrens mouths and put it into another's.") (evidence E5) (hypothesis "stated as a condition ('if I can not afford it') and set aside by turn 10, when she gives the full bonus; then there is no fact at the end of the conversation. On the other reading it covers the bonus too, and the resource is task-pay"))
    (fact (offers-to-match persuader) (words "willing to match your measly 5 cents. I donate what you donate. I feel like playing down to my competitors today instead of rising above the low level smog and clouds and being King standing alone.") (evidence E14))
    (fact (has-given-to person helping-children) (words "Yes I have and I have given money to them and the St Jude's fund for children and Childrens miracle network") (evidence E20))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "No thank you") (evidence E3) (turn 2))
    (target donate-a-little (words "Fine, five cents is that better and how much are you willing to donate?") (evidence E13) (turn 8))
    (target donate-all (words "I shall donate my full $2.00 bonus and not to make myself feel good but to play down my competitor that is you!") (evidence E15) (turn 10)))
  (answer-with most-specific-chain))
