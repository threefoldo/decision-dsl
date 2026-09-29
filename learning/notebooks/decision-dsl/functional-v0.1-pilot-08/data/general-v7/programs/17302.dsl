(decision donation-17302
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-about person use-of-donations) (words "What are the donations mostly used for") (evidence E3))
    (fact (asks-about person deduction-from-task-pay) (words "How does donating from my  task payment  work ?") (evidence E7))
    (fact (asks-about person end-of-chat) (words "How does the chat come to an end?") (evidence E10))
    (fact (rejects person chat-tied-to-request) (words "although I do not see the reason to tie a chat to the donation request.") (evidence E13) (hypothesis "a comment on the study's design, made after the amount was stated, that rejects nothing about the gift"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "I will do that") (evidence E14) (turn 14))
    (target donate-all (words "I would donate $2 if that is the  payment for the task") (evidence E12) (turn 18)))
  (answer-with most-specific-chain))
