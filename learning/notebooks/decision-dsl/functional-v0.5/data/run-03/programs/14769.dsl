(decision donation-14769
  (uses pfg-donation-v4)
  (events
    (event (asks-for persuader donate-a-little) (words "I was wondering if you would be willing to donate a portion of your task money to this worthy cause?") (evidence E5) (turn 11) (hypothesis "the words may instead be read as (asks-for-some persuader helping-children-abroad)") (alternative (asks-for-some persuader helping-children-abroad)))
    (event (asks-for-some persuader helping-children-abroad) (words "may I ask how much you are willing to donate at this time/") (evidence E11) (turn 15)))
  (states
    (state (moved-by-need person helping-children) (words "I love helping children and animals in need and I know a lot of children are malnourished in the world, it's sad.") (evidence E6) (turn 12)))
  (preferences
    (preference (values person helping-children) (words "I love helping children and animals in need and I know a lot of children are malnourished in the world, it's sad.") (evidence E6) (turn 12))
    (preference (interested-in person helping-children-abroad) (words "Thank you, I looked at the website and I would love to donate to Save the Children") (evidence E10) (turn 14)))
  (statements
    (choice donate-a-little (words "I would like to donate half of the money I earn on this task, which will be 1.00") (evidence E12) (turn 16))))
