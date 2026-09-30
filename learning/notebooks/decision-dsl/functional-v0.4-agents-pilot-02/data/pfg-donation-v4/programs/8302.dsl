(decision donation-8302
  (uses pfg-donation-v4)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-for-some persuader helping-children-abroad) (words "Would you consider making a donation from your task payment?") (evidence E4) (turn 5))
    (fact (moves-action-later person donate-all) (words "Not at this time.") (evidence E6) (turn 6))
    (fact (moves-action-later person donate-a-little) (words "Not at this time.") (evidence E6) (turn 6))
    (fact (moved-by-need person helping-children) (words "Yes it does.") (evidence E8) (turn 8))
    (fact (doubts-effect person donate-all) (words "It's unfortunate that some people have to live under the rule of extremely corrupt governments.") (evidence E9) (turn 8) (hypothesis "corrupt governments mean aid may not reach children; other reading: it only says why children suffer, with no bearing on the gift"))
    (fact (doubts-effect person donate-a-little) (words "It's unfortunate that some people have to live under the rule of extremely corrupt governments.") (evidence E9) (turn 8) (hypothesis "as for donate-all: a doubt that aid reaches children under corrupt governments; other reading: a remark on why children suffer"))
    (fact (means-limited person money) (words "The struggle is real") (evidence E12) (turn 8) (hypothesis "'The struggle is real' is the person's own strain against giving from the payment; other reading: a general complaint about the world"))
    (fact (gave-example persuader charity) (words "But I still try to give back and help others, even if it's just a measly dollar to help someone buy a burger.") (evidence E13) (turn 9))
    (fact (has-given-to person charity) (words "I also donate from time to time.") (evidence E14) (turn 10))
    (fact (moves-action-later person donate-all) (words "Just not doing it right now.") (evidence E15) (turn 10) (hypothesis "reading A (nearer): their giving in general is paused for now, which no predicate states; this fact is reading B, that this request is put off"))
    (fact (moves-action-later person donate-a-little) (words "Just not doing it right now.") (evidence E15) (turn 10) (hypothesis "as for donate-all: reading A, a paused habit of giving in general"))
    (fact (doubts-effect person donate-all) (words "But probably not because money talks") (evidence E18) (turn 14) (hypothesis "'money talks' means a gift would not change things; other reading: a general remark answering the persuader's hope, not about the gift"))
    (fact (doubts-effect person donate-a-little) (words "But probably not because money talks") (evidence E18) (turn 14) (hypothesis "as for donate-all: 'money talks' read as doubt that the gift helps"))
    (fact (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now? Your donation will be directly deducted from your task payment. You can choose any amount from $0 to all your payment ($2).") (evidence E19) (turn 15)))
  (targets
    (target give-nothing (words "No.") (evidence E5) (turn 6))
    (target give-nothing (words "I would like to donate $0") (evidence E20) (turn 16)))
  (statements
)
  (answer-with most-specific-chain))
