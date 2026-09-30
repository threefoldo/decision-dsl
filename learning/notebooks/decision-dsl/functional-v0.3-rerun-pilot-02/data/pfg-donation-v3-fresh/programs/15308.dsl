(decision donation-15308
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (contributes-regularly person charity) (words "yes,I like to donate.") (evidence E2) (turn 4) (hypothesis "'yes, I like to donate' may state only a liking for giving, with no stated practice"))
    (fact (asks-for persuader donate-a-little) (words "I am going to donate part of my payment from this task to them, just a small amount. Would you be willing to donate a small amount as well?") (evidence E6) (turn 9))
    (fact (takes persuader donate-a-little) (words "I am going to donate part of my payment from this task to them, just a small amount. Would you be willing to donate a small amount as well?") (evidence E6) (turn 9))
    (fact (same-situation persuader person) (words "I am going to donate part of my payment from this task to them, just a small amount. Would you be willing to donate a small amount as well?") (evidence E6) (turn 9))
    (fact (takes persuader donate-a-little) (words "It looks like it costs .77 a day can shelter a family. I think I will donate .40") (evidence E8) (turn 11))
    (fact (small-is-enough person helping-children-abroad) (words "Yes, You are Right.We can save a family but our donation really help them a little.") (evidence E10) (turn 14) (hypothesis "'our donation really help them a little' may say the small gift does little, not that it is enough"))
    (fact (has-given-to person helping-people-in-need) (words "yes, Her many people suffering for their food shelter everything. I have donated  them.") (evidence E11) (turn 18))
    (fact (contributes-regularly person helping-people-in-need) (words "I felt so bad for all.So, I doing my best for them by small  donation and small things like food,clothes") (evidence E12) (turn 20))
    (fact (moved-by-need person helping-people-in-need) (words "I felt so bad for all.So, I doing my best for them by small  donation and small things like food,clothes") (evidence E12) (turn 20)))
  (targets
    (target donate-a-little (words "Yes, sure I will also like to donate them.") (evidence E7) (turn 10))
    (target donate-a-little (words "I like to donate 0.40. Let's save a family.") (evidence E9) (turn 12)))
  (statements
    (approval (approves person helping-children-abroad) (words "Really, that's a great to hear.") (evidence E5)))
  (answer-with most-specific-chain))
