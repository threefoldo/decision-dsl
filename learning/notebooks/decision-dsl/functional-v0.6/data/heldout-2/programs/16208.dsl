(decision donation-16208
  (uses discovered-v1)
  (events
    (event (asks-about person recipient-purpose) (words "is it for kids with Cancer?") (evidence E5) (turn 4))
    (event (gave-example persuader helping-children-abroad) (words "I have donated before to the charity.") (evidence E20) (turn 7))
    (event (claims-effective persuader helping-children-abroad) (words "It felt great to see a little reflection of what my donation was helping to do.") (evidence E21) (turn 9) (hypothesis "the words may instead be read as (appeals-to persuader good-feeling)") (alternative (appeals-to persuader good-feeling)))
    (event (asks-for-some persuader helping-children-abroad) (words "How much would you like to donate now?") (evidence E2) (turn 11))
    (event (asks-about person means-of-giving) (words "how would i do it now") (evidence E11) (turn 12))
    (event (states-payment persuader 2) (words "Well, you would just tell me what you would like to donate out of your $2.") (evidence E4) (turn 13))
    (event (leaves-choice-to persuader person) (words "However, it is completely up to you! Your time is valuable.") (evidence E22) (turn 13))
    (event (asks-about person ending-task) (words "do i close this window now") (evidence E16) (turn 18)))
  (states
    (state (moved-by-need person helping-children) (words "I also hate seeing children so helpless.") (evidence E6) (turn 6))
    (state (feels-good-about person trying-to-help) (words "anything helps and It would make me feel better to know that I tried even if it not a big amount, I will donate what I can and continue.") (evidence E10) (turn 10))
    (state (feels-bad-about person give-nothing) (words "i feel horrible only saying $0") (evidence E12) (turn 14)))
  (beliefs
    (belief (sees-other-ways person helping-children-abroad) (words "I am sure there are many ways to help") (evidence E8) (turn 8))
    (belief (small-is-enough person helping-children-abroad) (words "anything helps and It would make me feel better to know that I tried even if it not a big amount, I will donate what I can and continue.") (evidence E10) (turn 10) (hypothesis "'anything helps' says every amount counts, not that a small amount achieves the goal")))
  (preferences
    (preference (moves-action-later person donate-a-little) (words "I will absolutely look to donating something later, just because I have always wanted to anyways and now this so why not.") (evidence E9) (turn 10) (hypothesis "'later' may mean later in this conversation, a gift from the task payment (F7), not a gift outside the setting"))
    (preference (moves-action-later person donate-all) (words "I will absolutely look to donating something later, just because I have always wanted to anyways and now this so why not.") (evidence E9) (turn 10) (hypothesis "'later' may mean later in this conversation, a gift from the task payment (F7), not a gift outside the setting"))
    (preference (interested-in person charity) (words "I will absolutely look to donating something later, just because I have always wanted to anyways and now this so why not.") (evidence E9) (turn 10))
    (preference (moves-action-later person donate-a-little) (words "because i want to go the website with my daughter and look it over and then donate there so she can be part of it") (evidence E14) (turn 14) (because (aims-at person child-takes-part)))
    (preference (moves-action-later person donate-all) (words "because i want to go the website with my daughter and look it over and then donate there so she can be part of it") (evidence E14) (turn 14) (because (aims-at person child-takes-part))))
  (habits
    (habit (seldom-gives person charity) (words "I never really have donated to any organization.") (evidence E19) (turn 8)))
  (goals
    (goal (aims-at person child-takes-part) (words "because i want to go the website with my daughter and look it over and then donate there so she can be part of it") (evidence E14) (turn 14))
    (goal (aims-at person teach-child-kindness) (words "my daughter to see that she should do things like this out of kindness and for the children") (evidence E15) (turn 16)))
  (relations
    (relation (related-to person daughter parent-of) (words "with my daughter") (evidence E18) (turn 14)))
  (statements
    (choice (one-of donate-all donate-a-little) (words "anything helps and It would make me feel better to know that I tried even if it not a big amount, I will donate what I can and continue.") (evidence E10) (turn 10))
    (choice give-nothing (words "i will say $0.00") (evidence E13) (turn 14))
    (reason (for E10) (interested-in person charity) (words "I will absolutely look to donating something later, just because I have always wanted to anyways and now this so why not.") (evidence E9) (turn 10))
    (reason (for E10) (feels-good-about person trying-to-help) (words "anything helps and It would make me feel better to know that I tried even if it not a big amount, I will donate what I can and continue.") (evidence E10) (turn 10))
    (reason (for E10) (small-is-enough person helping-children-abroad) (words "anything helps and It would make me feel better to know that I tried even if it not a big amount, I will donate what I can and continue.") (evidence E10) (turn 10))
    (reason (for E13) (moves-action-later person donate-a-little) (words "because i want to go the website with my daughter and look it over and then donate there so she can be part of it") (evidence E14) (turn 14))
    (reason (for E13) (moves-action-later person donate-all) (words "because i want to go the website with my daughter and look it over and then donate there so she can be part of it") (evidence E14) (turn 14))
    (reason (for E13) (aims-at person child-takes-part) (words "because i want to go the website with my daughter and look it over and then donate there so she can be part of it") (evidence E14) (turn 14))
    (reason (for E13) (aims-at person teach-child-kindness) (words "my daughter to see that she should do things like this out of kindness and for the children") (evidence E15) (turn 16))
    (judgment (approves person helping-children-abroad) (words "if there is one i support it would definately be this one.") (evidence E7) (turn 8))))
