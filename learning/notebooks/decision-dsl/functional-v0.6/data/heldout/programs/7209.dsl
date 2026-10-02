(decision donation-7209
  (uses discovered-v1)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "Are you interested in helping us?") (evidence E2) (turn 3))
    (event (leaves-undecided person) (words "Well I am interested in hearing what you have to say, but I don't know if I will help you yet.") (evidence E13) (turn 4))
    (event (asks-about person helping-children-abroad) (words "What is the cause?") (evidence E4) (turn 4))
    (event (asks-about person helping-children-abroad) (words "What is the organization about?") (evidence E5) (turn 6))
    (event (asks-about person helping-children-abroad) (words "That is a very wonderful cause, but is this a nonprofit or for profit organization?") (evidence E6) (turn 8))
    (event (claims-effective persuader helping-children-abroad) (words "All money except 1% goes straight to the children and families.") (evidence E20) (turn 9))
    (event (asks-about person helping-children-abroad) (words "Are these children from around the globe or just a specific country?") (evidence E7) (turn 10))
    (event (asks-about person helping-children-abroad) (words "How young and old are the children that get this help?") (evidence E8) (turn 12))
    (event (asks-about person helping-children-abroad) (words "How much of a donation would I need to make to make a difference?") (evidence E9) (turn 14))
    (event (asks-about person helping-children-abroad) (words "hmm yeah that is doable, but what amount will be enough to help?") (evidence E10) (turn 16))
    (event (claims-effective persuader donate-a-little) (words "Even twenty-five cents will help.") (evidence E21) (turn 17))
    (event (asks-for persuader donate-a-little) (words "But would you like to double that to fifty cents?") (evidence E22) (turn 19))
    (event (acknowledges-gift persuader person) (words "I will take your donation of fifty cents and give to them.") (evidence E23) (turn 21)))
  (states
    (state (feels-good-about person helping-children-abroad) (words "Well that's definitely very comforting.") (evidence E14) (turn 10)))
  (beliefs
    (belief (distrusts person charity) (words "I know that some charities keep a lot of the money for themselves.") (evidence E19) (turn 10) (hypothesis "a caution about some charities, not distrust of charities as a kind"))
    (belief (small-is-enough person helping-children) (words "I was just making sure that even a little will help.") (evidence E15) (turn 18)))
  (preferences
    (preference (values person charity) (words "Yeah I do like to help people with good causes.") (evidence E12) (turn 2)))
  (statements
    (choice donate-a-little (words "Yeah I could definitely double that to 50 cents.") (evidence E16) (turn 20))
    (choice donate-a-little (words "Thank you for taking the 50 cents out and you're very welcome.") (evidence E17) (turn 22))
    (judgment (approves person helping-children-abroad) (words "That is a very wonderful cause, but is this a nonprofit or for profit organization?") (evidence E6) (turn 8))))
