(decision donation-18825
  (uses discovered-v1)
  (events
    (event (asks-about persuader past-giving) (words "Ever donated to one of those save the kids charities?") (evidence E5) (turn 15))
    (event (gave-example persuader helping-children) (words "Sometimes, I just throw a dollar or 2 out to help a kid get some food or a snack.") (evidence E8) (turn 17))
    (event (has-given-to person helping-children) (words "well yeah I've done that but not donated to a charitable organization") (evidence E9) (turn 18))
    (event (asks-about persuader donate-a-little) (words "Hypothetical... if you could give a kid a dollar or 2 right now for some food to eat.. even for one meal.. would you?") (evidence E10) (turn 19))
    (event (asks-for persuader donate-a-little) (words "I can give the chance to do so right now if you would like?") (evidence E1) (turn 21))
    (event (asks-about person match) (words "would you match it?") (evidence E13) (turn 22))
    (event (offers-to-match persuader) (words "I sure would.") (evidence E15) (turn 23))
    (event (asks-for persuader donate-a-little) (words "Mind if it is deducted from your task payment?") (evidence E17) (turn 25)))
  (states
    (state (feels-duty person helping-children) (words "yes I would...kids should never go hungry for any reason, its not their fault if their parents can't afford to feed them or what not.") (evidence E11) (turn 20)))
  (preferences
    (preference (puts-first person mentoring) (words "I prefer to spend time mentoring over monatary donations") (evidence E7) (turn 16))
    (preference (interested-in person helping-children) (words "yes I would...kids should never go hungry for any reason, its not their fault if their parents can't afford to feed them or what not.") (evidence E11) (turn 20) (because (feels-duty person helping-children)))
    (preference (considers person donate-a-little) (words "If I was to donate a $1 would you match it?") (evidence E12) (turn 22)))
  (habits
    (habit (seldom-gives person helping-children) (words "no I haven't.") (evidence E6) (turn 16))
    (habit (seldom-gives person charity) (words "well yeah I've done that but not donated to a charitable organization") (evidence E20) (turn 18)))
  (relations
    (relation (related-to person car-sales works-in) (words "I work in Car sales") (evidence E2) (turn 6))
    (relation (related-to person rural-area lives-in) (words "I work in a rural area...Most of where I live in rural and country, lol.") (evidence E3) (turn 12))
    (relation (related-to person adopted-children cares-for) (words "I have two that I\\'ve 'adopted' because their parents chose drugs over them and I spend as much time with them as I can") (evidence E4) (turn 14)))
  (statements
    (choice donate-a-little (words "Than we have reached a donation agreement true?") (evidence E16) (turn 24))
    (choice donate-a-little (words "I absolutely do not mind at all") (evidence E18) (turn 26))
    (reason (for E16) (offers-to-match persuader) (words "If I was to donate a $1 would you match it?") (evidence E14) (turn 22))
    (claim (takes person donate-a-little) (by persuader) (words "Alright then a donation of 1$ will be deducted from your task payment.") (evidence E19) (turn 27))))
