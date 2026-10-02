(decision donation-6527
  (uses discovered-v1)
  (events
    (event (takes persuader donate-all) (words "I am donating 100% of my hit earnings as this is just a means to keep my mind working.") (evidence E19) (turn 17)))
  (events
    (event (asks-about person helping-children-abroad) (words "what kind of foundation is that?") (evidence E5) (turn 4))
    (event (claims-effective persuader helping-children-abroad) (words "Save the Children turns 98% of donations directly into helping the children.") (evidence E8) (turn 7))
    (event (asks-about person countries-served) (words "Do they have any specific countries or regions they focus on?") (evidence E10) (turn 10))
    (event (asks-for persuader donate-a-little) (words "Any chance you would consider donating 50% of what you will earn for completing this hit?") (evidence E2) (turn 13))
    (event (asks-for persuader donate-a-little) (words "Would 10% of your hit earnings be possible?") (evidence E3) (turn 15)))
  (states
    (state (regrets person executive-pay) (words "I bet the foundation takes a huge chunk of the donations though, most of the non-profit CEOs are making crazy money, which really bugs me.") (evidence E7) (turn 6))
    (state (feels-good-about person helping-children-abroad) (words "Well that's wonderful to hear, glad to see some organizations are actually doing what they preach so much about.") (evidence E9) (turn 8))
    (state (moved-by-need person helping-children-abroad) (words "I can't imagine the living conditions for some of those kids.") (evidence E11) (turn 12))
    (state (needed-for task-pay essentials) (words "I use MTurk to pay bills") (evidence E14) (turn 14))
    (state (means-limited person task-pay) (words "I'm not sure I could donate that much") (evidence E13) (turn 14) (because (needed-for task-pay essentials)))
    (state (hopes-effective person donate-a-little) (words "I hope enough of us work on donate for it to make some meaningful difference to the children.") (evidence E20) (turn 18))
    (state (hopes-effective person donate-all) (words "I hope enough of us work on donate for it to make some meaningful difference to the children.") (evidence E20) (turn 18))
    (state (feels-good-about person giving-opportunity) (words "Glad to have the opportunity, it feels easier to donate money this way than to take cash out of my wallet and donate it") (evidence E21) (turn 20))
    (state (finds-easy person giving-from-task-pay) (words "Glad to have the opportunity, it feels easier to donate money this way than to take cash out of my wallet and donate it") (evidence E21) (turn 20)))
  (beliefs
    (belief (distrusts person charity) (words "I bet the foundation takes a huge chunk of the donations though, most of the non-profit CEOs are making crazy money, which really bugs me.") (evidence E7) (turn 6))
    (belief (knows-need person helping-children-abroad) (words "I've seen pictures of the starving children from down there and it's pretty rough.") (evidence E12) (turn 12))
    (belief (believes-effective person donate-a-little) (words "it is for the kids after all and the organization does make sure almost all the money goes to them.") (evidence E17) (turn 16))
    (belief (believes-effective person donate-all) (words "it is for the kids after all and the organization does make sure almost all the money goes to them.") (evidence E17) (turn 16)))
  (preferences
    (preference (considers person donate-a-little) (words "I may be able to donate a small portion.") (evidence E15) (turn 14))
    (preference (values person helping-children) (words "it is for the kids after all and the organization does make sure almost all the money goes to them.") (evidence E17) (turn 16)))
  (habits
    (habit (seldom-gives person charity) (words "Not particularly, I mean I wouldn't ignore an elderly person who fell down in front of me but I don't usually do charity or volunteer work.") (evidence E4) (turn 2)))
  (statements
    (choice donate-a-little (words "I guess I could do 10%") (evidence E16) (turn 16))
    (choice donate-all (by persuader) (words "I am donating 100% of my hit earnings as this is just a means to keep my mind working.") (evidence E19) (turn 17))
    (reason (for E16) (values person helping-children) (words "it is for the kids after all and the organization does make sure almost all the money goes to them.") (evidence E17) (turn 16))
    (reason (for E16) (believes-effective person donate-a-little) (words "it is for the kids after all and the organization does make sure almost all the money goes to them.") (evidence E17) (turn 16))
    (judgment (approves person helping-children-abroad) (words "Oh that sounds good.") (evidence E6) (turn 6))
    (judgment (doubts person helping-children-abroad) (words "I bet the foundation takes a huge chunk of the donations though, most of the non-profit CEOs are making crazy money, which really bugs me.") (evidence E7) (turn 6))
    (judgment (approves person helping-children-abroad) (words "Well that's wonderful to hear, glad to see some organizations are actually doing what they preach so much about.") (evidence E9) (turn 8))
    (judgment (approves person helping-children-abroad) (words "it is for the kids after all and the organization does make sure almost all the money goes to them.") (evidence E17) (turn 16))))
