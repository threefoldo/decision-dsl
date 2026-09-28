;; PersuasionForGood conversation 4365 (process test 01). Hand-written from the conversation.
(decision donation-4365
  (uses general-v1)
  (asks "After the conversation, does the persuadee donate part of the task payment, or give nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (needed-for weekly-paycheck essentials) (words "as I have bills to pay") (evidence turn-4))
    (fact (values person helping-children-abroad) (words "I am so grateful there is a way for me to help financially!!!") (evidence turn-6))
    (fact (moves-action-later person donate-all) (words "You can send me the information with the email you have on file for me.") (evidence turn-9)
          (hypothesis "a request for a receipt, not a postponed action")))
  (targets
    (target donate-all (words "I will happily donate my whole payment for this task. :)") (evidence turn-5)))
  (answer-with most-specific-chain))
