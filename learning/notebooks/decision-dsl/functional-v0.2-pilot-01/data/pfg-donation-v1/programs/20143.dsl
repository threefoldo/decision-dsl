(decision donation-20143
  (uses pfg-donation-v1)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-for-some persuader charity) (words "Would you consider donating?") (evidence E4))
    (fact (interested-in person charity) (words "yes i plant to donate. you?") (evidence E5))
    (fact (asks-about person persuader-amount) (words "ya how much you donate") (evidence E8))
    (fact (asks-about person rules-of-giving) (words "Any rules in charity") (evidence E10))
    (fact (moves-action-later person donate-all) (words "ok i will plan to donate next week") (evidence E12) (hypothesis "The persuader's redirect to today (E13) may have replaced the next-week plan, since the amount in E14 is named without 'next week'; if so the action is not moved outside the setting."))
    (fact (moves-action-later person donate-a-little) (words "ok i will plan to donate next week") (evidence E12) (hypothesis "The persuader's redirect to today (E13) may have replaced the next-week plan, since the amount in E14 is named without 'next week'; if so the action is not moved outside the setting."))
    (fact (asks-for persuader donate-a-little) (words "That is great to hear, but you can donate a few cents today. How much would you like to donate?") (evidence E13))
    (fact (names-amount person five-dollars) (words "i willing to donate 5$") (evidence E14))
    (fact (seldom-gives person charity) (words "no i didnot donate") (evidence E3)))
  (targets
    (target (one-of donate-all donate-a-little) (words "i willing to donate 5$") (evidence E14) (turn 20)))
  (statements
    (approval (approves person helping-children-abroad) (words "oh it is very great") (evidence E7)))
  (answer-with most-specific-chain))
