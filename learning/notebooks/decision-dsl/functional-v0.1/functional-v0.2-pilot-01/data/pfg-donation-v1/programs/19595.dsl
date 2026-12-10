(decision donation-19595
  (uses pfg-donation-v1)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (takes-task-as person asking-the-persuader-to-give) (words "How much you willing to pay?") (evidence E8))
    (fact (contributes-regularly person helping-children) (words "I already help children charity with WE CARE organization") (evidence E7))
    (fact (says-covered person helping-children) (words "I already help children charity with WE CARE organization") (evidence E7) (hypothesis "'I already help' may mark the need as covered by WE CARE; it may equally just report the habit, with no claim that it covers this request."))
    (fact (values person helping-children) (words "Ok please help to children without parents and realtives") (evidence E6))
    (fact (leaves-undecided person) (words "no, please talk until conversation end") (evidence E11))
    (fact (seldom-gives persuader charity) (words "I don't give any donation to charity.") (evidence E4)))
  (targets
)
  (statements
)
  (answer-with most-specific-chain))
