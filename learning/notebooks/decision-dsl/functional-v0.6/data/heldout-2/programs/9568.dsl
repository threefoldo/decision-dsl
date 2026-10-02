(decision donation-9568
  (uses discovered-v1)
  (events
    (event (asks-for persuader donate-a-little) (words "Hello would you like to donate little amount of money to a a children's charity called Save the Children.") (evidence E3) (turn 1) (hypothesis "the words may instead be read as (asks-for-some persuader helping-children-abroad)") (alternative (asks-for-some persuader helping-children-abroad)))
    (event (asks-about person reason-to-give) (words "Why would I want to do that?") (evidence E4) (turn 2))
    (event (concedes-choice persuader person) (words "if you dont want to donate to charity called Save the Children. its your choice.. its your money.") (evidence E8) (turn 11))
    (event (concedes-choice persuader person) (words "I dont care if you donate or not.") (evidence E11) (turn 13))
    (event (asks-about person persuader-motive) (words "Then why are you asking me to do it.") (evidence E12) (turn 14))
    (event (asks-about person helping-children-abroad) (words "What are you saving these children from?") (evidence E13) (turn 14)))
  (states
    (state (put-off-by person persuader) (words "Why would you think you could convince me like that?") (evidence E17) (turn 20)))
  (beliefs
    (belief (has-alternatives person charity) (words "For instance homeless shelters, food pantries, environmental causes.") (evidence E7) (turn 10))
    (belief (takes-task-as persuader submitting-survey) (words "all i need is to submit this survey.") (evidence E15) (turn 17)))
  (preferences
    (preference (dislikes person children) (words "Children are irritating.") (evidence E5) (turn 6))
    (preference (puts-first person other-charities) (words "There are much more worthwhile charities than those that promote children.") (evidence E6) (turn 8)))
  (statements
    (choice give-nothing (words "I can guarantee you I would never") (evidence E9) (turn 12))
    (reason (for E9) (dislikes person children) (words "Children are irritating.") (evidence E5) (turn 6))
    (reason (for E9) (puts-first person other-charities) (words "There are much more worthwhile charities than those that promote children.") (evidence E6) (turn 8))
    (judgment (doubts person helping-children-abroad) (words "It seems implicit in the title of the charity unless its a fraud.") (evidence E14) (turn 16))
    (judgment (doubts person donate-a-little) (words "So you weren't even serious about asking me to throw away money on children?") (evidence E16) (turn 18))))
