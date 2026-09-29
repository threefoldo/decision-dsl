(decision donation-19099
  (uses pfg-donation-v2)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (contributes-regularly person charity) (words "I'm not familiar with them but I'm involved with other charitable organizations like world vision and united way") (evidence E7))
    (fact (asks-about person what-the-charity-does) (words "Unfortunately no. What do they do?") (evidence E3))
    (fact (moved-by-need person helping-children) (words "I agree! It's heartbreaking to see some of the images in the news involving children from around the world") (evidence E9))
    (fact (values person helping-children) (words "There are numerous non profit agencies in the city I'm from where they collect food and money for these children. I'm glad steps are being taken to fight this!") (evidence E11))
    (fact (asks-about person persuader-involvement) (words "Are you actively involved with 'save the children'?") (evidence E6))
    (fact (asks-about person persuader-involvement) (words "Sounds good. How are you involved with them? Do you work for them or do you support their cause by volunteering and donations?") (evidence E13))
    (fact (asks-for-some persuader helping-children-abroad) (words "Would you be willing to donate to Save the Children now?  Your donation will be directly deducted from your task payment.  You can choose any amount up to $2.") (evidence E2)))
  (targets
    (target donate-a-little (words "Yes definitely. I'll donate $1 from my task payment.") (evidence E14) (turn 18)))
  (statements
    (approval (approves person helping-children-abroad) (words "That's awesome! It's always great when children are taken care of!") (evidence E4)))
  (answer-with most-specific-chain))
