;; Conversation 1154 on the layered libraries: the scenario gives the options and world facts; the program gives
;; only this person's facts and statements.
(decision donation-1154
  (uses pfg-donation-v1)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (facts
    (fact (needed-for task-pay essentials) (words "Grinding it out to make all ends meet.") (evidence E6))
    (fact (contributes-regularly person charity) (words "I donate to other organizations on a yearly basis already.") (evidence E3))
    (fact (says-covered person charity) (words "I donate to other organizations on a yearly basis already.") (evidence E3)))
  (targets (target give-nothing (words "No thank you.") (evidence E2) (turn 3)))
  (answer-with most-specific-chain))
