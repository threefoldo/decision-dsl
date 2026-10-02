(decision donation-5725
  (uses discovered-v1)
  (events
    (event (claims-effective persuader helping-children-abroad) (words "Save the Children is reputable and every dollar they raise goes to feed families.") (evidence E3) (turn 3))
    (event (asks-about person helping-children-abroad) (words "What else can you tell me about the charity?") (evidence E4) (turn 4))
    (event (asks-about person countries-served) (words "Which countries do they work in?") (evidence E5) (turn 4))
    (event (asks-about person unit-cost) (words "How much of a donation would one have to make to feed a family for a week?") (evidence E6) (turn 6))
    (event (cites-unit-cost persuader helping-children-abroad 5) (words "5.00 a week would feed one family for a week. Do you spend 5.00 a week on a coffee?") (evidence E7) (turn 7))
    (event (asks-for persuader donate-all) (words "Then would you be willing to donate all of the money you make on this hit to the organization?") (evidence E2) (turn 9))
    (event (appeals-to persuader moral-duty) (words "It is our moral responsibility to help feed the hungry.") (evidence E10) (turn 9))
    (event (asks-for-some persuader helping-children-abroad) (words "I hope that each of us can make a conscious decision to start donating some of our paychecks each week to help children and families around the world.") (evidence E14) (turn 13))
    (event (acknowledges-gift persuader person) (words "thank you for agreeing to donate today!") (evidence E18) (turn 19)))
  (states
    (state (located-in person united-states) (words "Yes, I do") (evidence E16) (turn 16)))
  (beliefs
    (belief (believes-provided-for person united-states) (words "We have SO many places to go to for help") (evidence E13) (turn 12) (hypothesis "only polite agreement with the persuader, with no view of their own")))
  (preferences
    (preference (recruits-others-for person helping-children-abroad) (words "I'm going to tell more people about the charity") (evidence E15) (turn 14))
    (preference (wants-assured-of person reputable) (words "I always prefer going through organizations I have researched to make sure they're reputable as well") (evidence E17) (turn 18) (hypothesis "'as well' agrees that this charity is reputable already (an approval), rather than a check still to be made")))
  (habits
    (habit (spends-regularly-on person coffee) (words "I spend more than that on coffee every week!") (evidence E9) (turn 8))
    (habit (researches-first person charity) (words "I always prefer going through organizations I have researched to make sure they're reputable as well") (evidence E17) (turn 18)))
  (statements
    (choice donate-all (words "I would do that") (evidence E11) (turn 10))))
