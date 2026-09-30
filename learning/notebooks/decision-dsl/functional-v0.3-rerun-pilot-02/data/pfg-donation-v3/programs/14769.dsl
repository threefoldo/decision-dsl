(decision donation-14769
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (values person helping-children) (words "I love helping children and animals in need and I know a lot of children are malnourished in the world, it's sad.") (evidence E4) (turn 12))
    (fact (moved-by-need person helping-children) (words "I love helping children and animals in need and I know a lot of children are malnourished in the world, it's sad.") (evidence E4) (turn 12))
    (fact (asks-about person helping-children-abroad) (words "Before I donate, How can I find out more about Save the children?") (evidence E5) (turn 12))
    (fact (interested-in person helping-children-abroad) (words "Thank you, I looked at the website and I would love to donate to Save the Children") (evidence E7) (turn 14))
    (fact (asks-for-some persuader helping-children-abroad) (words "may I ask how much you are willing to donate at this time/") (evidence E8) (turn 15))
    (fact (asks-about person means-of-payment) (words "How do i donate?") (evidence E10) (turn 18))
    (fact (pays-by person charity-website) (words "Ok, I will do that and I will also ask other people and family to donate as well.") (evidence E12) (turn 20) (hypothesis "after the persuader's answer the persuadee means to give through the website; alternatively the $1 still stands as a deduction from the pay"))
    (fact (asks-for persuader donate-a-little) (words "I was wondering if you would be willing to donate a portion of your task money to this worthy cause?") (evidence E3) (turn 11)))
  (targets
    (target donate-a-little (words "I would like to donate half of the money I earn on this task, which will be 1.00") (evidence E9) (turn 16)))
  (statements
)
  (answer-with most-specific-chain))
