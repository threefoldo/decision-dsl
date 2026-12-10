(decision donation-16187
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (contributes-regularly person helping-children) (words "Oh yeah, I donate to world vision, its the best for kids") (evidence E2) (hypothesis "'I donate to world vision' may mean a past gift rather than regular giving, (has-given-to person helping-children); and giving to another children's charity may compete with this one rather than give a reason for it"))
    (fact (moved-by-need person helping-children) (words "oh wow, that sounds important") (evidence E4) (hypothesis "'that sounds important' may be approval of the work, (approves person the-charitys-work), rather than being moved by the need"))
    (fact (asks-about person help-in-africa) (words "do they help children in africa") (evidence E7))
    (fact (asks-about person the-persuaders-own-giving) (words "do you donate to them?") (evidence E10))
    (fact (names-amount person one-dollar) (words "if you give 1 dollar i will also give 1 dollar") (evidence E15) (hypothesis "$1 of the $2 may count as a small part, which would make it donate-a-little"))
    (fact (asks-about person how-much-to-give) (words "how much should i give") (evidence E11))
    (fact (asks-for persuader donate-a-little) (words "Every little bit helps. Even a small amount!") (evidence E12) (hypothesis "'Every little bit helps. Even a small amount!' may be a claim that small gifts help, not a request for a small one"))
    (fact (leaves-undecided person) (words "How much do you like to donate to the charity now?") (evidence E17))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
