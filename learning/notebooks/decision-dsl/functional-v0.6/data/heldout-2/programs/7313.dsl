(decision donation-7313
  (uses discovered-v1)
  (events
    (event (has-given-to person charity) (words "yes i have donated") (evidence E3) (turn 4))
    (event (has-given-to person helping-children) (words "i donated to St Judes childrens hospital") (evidence E4) (turn 6))
    (event (asks-about person organization-age) (words "how old is this organization") (evidence E6) (turn 10))
    (event (answers persuader person organization-age) (words "It is fairly young but every new supporter and donation helps it grow each and everyday.") (evidence E7) (turn 11))
    (event (asks-about person funds-raised) (words "how much money have they raised so far") (evidence E8) (turn 12))
    (event (asks-about person asker-gift) (words "are you going to donate?") (evidence E10) (turn 14))
    (event (gave-example persuader helping-children-abroad) (words "I most deferentially have! Even the smallest donation will indeed help a lot of children and their families.") (evidence E11) (turn 15))
    (event (claims-effective persuader donate-a-little) (words "I most deferentially have! Even the smallest donation will indeed help a lot of children and their families.") (evidence E11) (turn 15))
    (event (asks-for-some persuader helping-children-abroad) (words "if you are interested you could choose to donate $0 or $2, followed by a short survey about your experience.") (evidence E2) (turn 15)))
  (states
    (state (knows-little-about person helping-children-abroad) (words "no i have not") (evidence E5) (turn 8)))
  (preferences
    (preference (intends person check-use-of-money) (words "i will to make sure they are legitimately using the money") (evidence E16) (turn 20))
    (preference (wants-assured-of person uses-money-legitimately) (words "i will to make sure they are legitimately using the money") (evidence E16) (turn 20)))
  (statements
    (choice donate-a-little (words "ok i would like to donate $1") (evidence E12) (turn 16))
    (choice donate-a-little (words "great thank you") (evidence E15) (turn 18))
    (choice (one-of donate-all donate-a-little) (by persuader) (words "I most deferentially have! Even the smallest donation will indeed help a lot of children and their families.") (evidence E11) (turn 15))
    (judgment (approves person helping-children-abroad) (words "i like the idea.") (evidence E9) (turn 14))))
