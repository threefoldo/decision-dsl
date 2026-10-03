(decision donation-15226
  (uses discovered-v1)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "you should consider donating some of your earnings to ' Save the Children.'") (evidence E6) (turn 7) (hypothesis "the words may instead be read as (asks-for persuader donate-a-little)") (alternative (asks-for persuader donate-a-little)))
    (event (asks-about person helping-children-abroad) (words "What do they do?") (evidence E7) (turn 8))
    (event (asks-about person recipient-reputation) (words "Do they have a good reputation?") (evidence E9) (turn 10))
    (event (points-to-need persuader helping-children-abroad) (words "More than half of the world's school-age refugee children _ 3.7 million _ are not in school.") (evidence E10) (turn 11))
    (event (cites-unit-cost persuader helping-children-abroad 0.77) (words "Just 77 Cents a day can shelter a refugee family.") (evidence E15) (turn 19)))
  (states
    (state (lacks person own-children) (words "No, I don't have any children.") (evidence E4) (turn 4))
    (state (means-limited person money) (words "I'm afraid I don't have much money, but I hope $.30 can at least help a little.") (evidence E16) (turn 20))
    (state (hopes-effective person donate-a-little) (words "I'm afraid I don't have much money, but I hope $.30 can at least help a little.") (evidence E16) (turn 20)))
  (beliefs
    (belief (knows-need person helping-children-abroad) (words "Maybe they have to help work to feed their families.") (evidence E11) (turn 12) (hypothesis "a guess offered as explanation, with no knowledge or feeling stated (F6 other reading)")))
  (preferences
    (preference (interested-in person helping-children-abroad) (words "I'd like to donate") (evidence E13) (turn 16))
    (preference (considers person donate-a-little) (words "Can I donate $.30?") (evidence E14) (turn 18)))
  (habits
    (habit (seldom-gives person charity) (words "I donate sometimes, but not very often.") (evidence E3) (turn 4)))
  (relations
    (relation (related-to person nieces-nephews has-many) (words "Quite a few, yes") (evidence E5) (turn 6) (hypothesis "the nieces and nephews make children's causes closer to them (F3 other reading)")))
  (statements
    (choice donate-a-little (words "I'm afraid I don't have much money, but I hope $.30 can at least help a little.") (evidence E16) (turn 20))
    (reason (for E16) (means-limited person money) (words "I'm afraid I don't have much money, but I hope $.30 can at least help a little.") (evidence E16) (turn 20))
    (judgment (approves person helping-children-abroad) (words "That sounds like an important cause.") (evidence E8) (turn 10))
    (judgment (approves person helping-children-abroad) (words "It's definitely a worthy cause.") (evidence E12) (turn 14))))
