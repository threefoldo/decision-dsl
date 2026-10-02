(decision donation-17567
  (uses discovered-v1)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "Today I\\'m representing an organization called 'Save the Children', an international group that aims to provide aid to children") (evidence E1) (turn 1))
    (event (asks-about person recipient) (words "Save them from what?") (evidence E3) (turn 2))
    (event (answers persuader person recipient) (words "If you choose to donate money, it goes to providing food to impoverished children") (evidence E2) (turn 3))
    (event (cites-rating persuader helping-children-abroad) (words "Save the Children has been recognized as reliable by charity rater.") (evidence E5) (turn 5))
    (event (asks-for-some persuader helping-children-abroad) (words "Maybe this could be an exception for you then?") (evidence E8) (turn 7))
    (event (asks-for-some persuader helping-children-abroad) (words "So you're not interested in donation at all?") (evidence E20) (turn 21))
    (event (leaves-undecided person) (words "So you're not interested in donation at all?") (evidence E20) (turn 21)))
  (beliefs
    (belief (opposes-goal person helping-children) (words "Maybe thats nature limiting overpopulation.") (evidence E9) (turn 8) (hypothesis "'Maybe' offers the view tentatively"))
    (belief (opposes-goal person helping-children) (words "There are too many children.") (evidence E14) (turn 14))
    (belief (opposes-goal person helping-children) (words "It sounds like nature is taking care of overpopulation.") (evidence E16) (turn 18))
    (belief (opposes-goal person helping-children) (words "Maybe the war is taking care of overpopulation.") (evidence E18) (turn 20) (hypothesis "'Maybe' offers the view tentatively")))
  (preferences
    (preference (puts-first person other-charities) (words "I can think of a lot more worthwhile charities.") (evidence E4) (turn 4))
    (preference (puts-first person other-charities) (words "my cents go to worthwhile charities not the ones in those three categories.") (evidence E11) (turn 10))
    (preference (values person homeless-relief) (words "Homeless shelters, food pantries, environmental stuff....") (evidence E13) (turn 12))
    (preference (values person food-pantries) (words "Homeless shelters, food pantries, environmental stuff....") (evidence E13) (turn 12))
    (preference (values person environment) (words "Homeless shelters, food pantries, environmental stuff....") (evidence E13) (turn 12))
    (preference (rejects person workforce-argument) (words "There are probably less doctors because the education is expensive not because there aren't enought children") (evidence E15) (turn 16)))
  (habits
    (habit (never-gives-to person helping-children) (words "There are three kinds of charities I never donate to:   children, diseases and veterans") (evidence E7) (turn 6) (hypothesis "the words may instead be read as (seldom-gives person helping-children)") (alternative (seldom-gives person helping-children)))
    (habit (never-gives-to person disease-charities) (words "There are three kinds of charities I never donate to:   children, diseases and veterans") (evidence E7) (turn 6))
    (habit (never-gives-to person veterans-charities) (words "There are three kinds of charities I never donate to:   children, diseases and veterans") (evidence E7) (turn 6)))
  (statements
    (claim (small-is-enough persuader helping-children-abroad) (by persuader) (words "Every cent helps") (evidence E10) (turn 9))))
