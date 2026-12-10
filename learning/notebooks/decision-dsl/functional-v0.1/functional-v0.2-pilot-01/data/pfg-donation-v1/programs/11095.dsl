(decision donation-11095
  (uses pfg-donation-v1)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-about person helping-children-abroad) (words "Tell me more about this charity before I make a decision.") (evidence E2))
    (fact (requires person most-money-to-mission) (words "That is important that most of the money goes to the charity and not into administration.") (evidence E5))
    (fact (contributes-regularly person charity) (words "I already have charities that I support on my own.") (evidence E13))
    (fact (says-covered person charity) (words "I already have charities that I support on my own.") (evidence E13) (hypothesis "the words may only report giving elsewhere, not that it covers this request; the reason is given after 'I understand, but', which favours the covered reading"))
    (fact (moves-action-later person donate-all) (words "Although I do appreciate all of your info, I am not interested in making a donation at this time.") (evidence E11) (hypothesis "'at this time' may be only a polite form of a flat no, which the second refusal supports"))
    (fact (moves-action-later person donate-a-little) (words "Although I do appreciate all of your info, I am not interested in making a donation at this time.") (evidence E11) (hypothesis "'at this time' may be only a polite form of a flat no, which the second refusal supports"))
    (fact (asks-for persuader donate-a-little) (words "Are you certain? Just a small donation can make a large impact on the entire life of a child") (evidence E12))
    (fact (holds-choice person) (words "I understand, but I already have charities that I support on my own.  Thank you, but no.") (evidence E15)))
  (targets
    (target give-nothing (words "Although I do appreciate all of your info, I am not interested in making a donation at this time.") (evidence E11) (turn 16))
    (target give-nothing (words "Thank you, but no.") (evidence E14) (turn 18)))
  (statements
    (approval (approves person helping-children-abroad) (words "That is quite a milestone.") (evidence E6)))
  (answer-with most-specific-chain))
