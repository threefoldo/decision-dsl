(decision donation-10658
  (uses discovered-v1)
  (events
    (event (claims-ineffective persuader donate-a-little) (words "Our penny donation really can not change the root of the problem since we do not have to start.") (evidence E7) (turn 7))
    (event (asks-for-some persuader helping-children-abroad) (words "https://support. URL ite/SPageNavigator/sponsorship.html#!/") (evidence E10) (turn 9))
    (event (asks-for-some persuader helping-children-abroad) (words "At the mean time, we could only done our best donate and help what we can.") (evidence E16) (turn 21)))
  (states
    (state (feels-duty person charity) (words "So I feel like it is our duty to donate, raise money, and work to help those around us.") (evidence E8) (turn 8) (hypothesis "the duty is to help those around them (their own community), which this charity is not: (feels-duty person local-community)"))
    (state (moved-by-need persuader helping-children-abroad) (words "I wish I could help everyone of the kids here.") (evidence E9) (turn 9)))
  (beliefs
    (belief (believes-neglected person helping-children) (words "I really think there should be a bigger focus on children's charity's.") (evidence E3) (turn 2))
    (belief (knows-need person helping-children) (words "Personally I have met so many families who have benefited from the Ronald McDonald charity.") (evidence E4) (turn 2) (hypothesis "what they saw is that such charities work for families (a view of their effect), not the need itself"))
    (belief (distrusts person charity) (words "And unfortunatly many of the charities are run by the 1% as well.") (evidence E14) (turn 20) (hypothesis "said of some charities only (the Red Cross, E15), not of charities as a kind")))
  (preferences
    (preference (intends person look-up-recipient) (words "I will have to take a look") (evidence E12) (turn 10)))
  (habits
    (habit (contributes-regularly person charity) (words "This is why I donate each month.") (evidence E5) (turn 4) (hypothesis "the monthly gift is to families in their own community (E6): (contributes-regularly person local-community), a kind this charity is not")))
  (goals
    (goal (aims-at person community-basic-needs) (words "To help insure that other families in my community are provided with their basic needs.") (evidence E6) (turn 4)))
  (statements
    (choice (one-of donate-all donate-a-little) (words "I will have to take a look and send in my donation!") (evidence E11) (turn 10))))
