(decision donation-10225
  (uses discovered-v1)
  (events
    (event (takes persuader donate-a-little) (words "I am 100% sure I am going to donate 80%-100% of my earnings for this survey to (Save the children)") (evidence E21) (turn 5))
    (event (takes persuader donate-a-little) (words "so I am going to Donate 70% and you will do the 30% .") (evidence E26) (turn 21)))
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "What do you think you will be donating ?") (evidence E2) (turn 5))
    (event (names-amount person usd-5) (words "I will try to donate at least five dollars.") (evidence E20) (turn 6))
    (event (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now?") (evidence E23) (turn 11))
    (event (asks-for persuader donate-a-little) (words "If you donate 30% I will donate 50% if you donate higher I will increase mine accordingly.") (evidence E25) (turn 13))
    (event (offers-to-match persuader) (words "If you donate 30% I will donate 50% if you donate higher I will increase mine accordingly.") (evidence E25) (turn 13)))
  (states
    (state (none-to-spare person money) (words "I don't have the money right now to donate.") (evidence E7) (turn 6))
    (state (feels-duty person charity) (words "It's only fair.") (evidence E9) (turn 8))
    (state (rapport-with person persuader) (words "Most people wouldn't give anything and it makes me really happy to meet someone that would help with whatever they can.") (evidence E14) (turn 16)))
  (preferences
    (preference (values person charity) (words "I think it's very important to donate to charities.") (evidence E6) (turn 4))
    (preference (moves-action-later person donate-a-little) (words "I will defiantly be donating at the first of September though.") (evidence E19) (turn 6) (hypothesis "a planned gift outside the task, not a deferral of this one"))
    (preference (considers person donate-a-little) (words "Out of the earnings I earn from this survey I would probably donate at least half.") (evidence E8) (turn 8) (hypothesis "at least half may reach all of the payment (considers donate-all)") (because (feels-duty person charity)))
    (preference (values person helping-children) (words "Especially if they are children.") (evidence E10) (turn 10) (hypothesis "a ranking: puts children first among charities (puts-first person helping-children)"))
    (preference (moves-action-later person donate-all) (words "However I will donate later.") (evidence E12) (turn 12))
    (preference (moves-action-later person donate-a-little) (words "However I will donate later.") (evidence E12) (turn 12))
    (preference (interested-in person helping-children-abroad) (words "I don't mind helping at all.") (evidence E15) (turn 18)))
  (statements
    (choice donate-a-little (by persuader) (words "I am 100% sure I am going to donate 80%-100% of my earnings for this survey to (Save the children)") (evidence E21) (turn 5))
    (choice give-nothing (words "At this time I can't donate any amount.") (evidence E11) (turn 12))
    (choice donate-a-little (words "Sure I will donate 30%.") (evidence E13) (turn 14))
    (choice donate-a-little (by persuader) (words "so I am going to Donate 70% and you will do the 30% .") (evidence E26) (turn 21))))
