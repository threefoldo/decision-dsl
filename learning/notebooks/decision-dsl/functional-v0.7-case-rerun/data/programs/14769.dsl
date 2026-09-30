(decision donation-14769
  (uses pfg-donation-v6)
  (events
    (event (asks-about person persuader) (words "Yes I have heard of save the children, do you work with them?") (evidence E4) (turn 10))
    (event (asks-for-some persuader helping-children-abroad) (words "I was wondering if you would be willing to donate a portion of your task money to this worthy cause?") (evidence E5) (turn 11) (hypothesis "the words may instead be read as (asks-for persuader donate-a-little)") (alternative (asks-for persuader donate-a-little)))
    (event (asks-about person helping-children-abroad) (words "Before I donate, How can I find out more about Save the children?") (evidence E7) (turn 12))
    (event (asks-for-some persuader helping-children-abroad) (words "may I ask how much you are willing to donate at this time/") (evidence E11) (turn 15))
    (event (asks-about person means-of-payment) (words "How do i donate?") (evidence E13) (turn 18)))
  (states
    (state (moved-by-need person helping-children) (words "I love helping children and animals in need and I know a lot of children are malnourished in the world, it's sad.") (evidence E6) (turn 12)))
  (preferences
    (preference (values person helping-children) (words "I love helping children and animals in need and I know a lot of children are malnourished in the world, it's sad.") (evidence E6) (turn 12))
    (preference (interested-in person helping-children-abroad) (words "Thank you, I looked at the website and I would love to donate to Save the Children") (evidence E10) (turn 14))
    (preference (pays-by person website) (words "Ok, I will do that and I will also ask other people and family to donate as well.") (evidence E15) (turn 20)))
  (statements
    (choice donate-a-little (words "I would like to donate half of the money I earn on this task, which will be 1.00") (evidence E12) (turn 16))
    (claim (says "Save the Children is a truly worthy cause supporting children's rights to healthcare and education (with its website)") (by persuader) (words "This is their website URL  it is a truly worthy cause, to support children's rights to healthcare, education, etc.") (evidence E8) (turn 13))))
