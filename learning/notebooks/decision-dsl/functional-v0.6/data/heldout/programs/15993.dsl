(decision donation-15993
  (uses discovered-v1)
  (events
    (event (takes persuader give-nothing) (words "Okay, you should give two dollars.  I can't give anything.  I need these two dollars to pay my bills.") (evidence E12) (turn 13)))
  (events
    (event (asks-about person recipient) (words "Do you know anything about the children's charity?") (evidence E3) (turn 4))
    (event (names-amount person 10) (words "Awww...I will give the unknown charity $10 I guess.") (evidence E6) (turn 10))
    (event (asks-about person donate-all) (words "What do you think?") (evidence E11) (turn 12))
    (event (asks-for persuader donate-all) (words "Okay, you should give two dollars.  I can't give anything.  I need these two dollars to pay my bills.") (evidence E12) (turn 13))
    (event (appeals-to persuader guilt) (words "How can you be so cruel!") (evidence E19) (turn 19))
    (event (appeals-to persuader pity) (words "'Where\\'s my Mama?' asks the poor orphan girl.") (evidence E21) (turn 21)))
  (states
    (state (knows-little-about person helping-children-abroad) (words "Awww...I will give the unknown charity $10 I guess.") (evidence E6) (turn 10))
    (state (needed-for task-pay essentials) (words "Me too.") (evidence E13) (turn 14) (hypothesis "'Me too' after 'I need these two dollars to pay my bills': the person also needs the pay for bills; other reading: agreement with 'you should give two dollars' (would be approves person donate-all)"))
    (state (feels-pressured person persuader) (words "I feel sort of ambushed, but I don't know what else to do.") (evidence E14) (turn 14))
    (state (feels-pressured person persuader) (words "That' swhy I feel ambushed.") (evidence E18) (turn 18) (because (requires person known-legit))))
  (beliefs
    (belief (takes-task-as person reaching-an-agreement) (words "It says here we must come to an agreement is explicitly made, and converse about it until that time.") (evidence E1) (turn 6))
    (belief (takes-task-as person reaching-an-agreement) (words "I have no idea. No instructions were given other than to chat here until we come to a donation agreement.") (evidence E8) (turn 12))
    (belief (takes-task-as person exchanging-messages) (words "We are supposed to type back and forth at least 10 times, this is my 6th.") (evidence E15) (turn 14)))
  (preferences
    (preference (values person helping-children) (words "I enjoy giving to children's charities.") (evidence E5) (turn 8) (hypothesis "other reading: (contributes-regularly person helping-children): 'enjoy giving' as a habit"))
    (preference (requires person known-modest-executive-pay) (words "I usually only donate to charities that I know their CEO isn't earning more than 2$250,000 a year") (evidence E16) (turn 16))
    (preference (requires person known-legit) (words "I don't like donating to any charity, let alone a children's charity, unless I know if it's legit") (evidence E17) (turn 18)))
  (goals
    (goal (aims-at person end-conversation) (words "Hopefully you agree and we can terminate this conversation.") (evidence E23) (turn 22)))
  (relations
    (relation (related-to person own-children parent-of) (words "I have four children, all of whom are grown up.") (evidence E4) (turn 8)))
  (statements
    (choice donate-all (words "Ok, I'll give two dollars then.") (evidence E9) (turn 12))
    (choice give-nothing (by persuader) (words "Okay, you should give two dollars.  I can't give anything.  I need these two dollars to pay my bills.") (evidence E12) (turn 13))
    (choice donate-all (words "You're the one who isn't willing to donate. Last time I checked I am at least trying to give $2") (evidence E20) (turn 20))
    (choice donate-all (words "Okay, my explicit agreement is to donate $2.") (evidence E22) (turn 22))
    (reason (for E12) (needed-for persuader-pay essentials) (words "Okay, you should give two dollars.  I can't give anything.  I need these two dollars to pay my bills.") (evidence E12) (turn 13))
    (reason (for E9) (feels-pressured person persuader) (words "I feel sort of ambushed, but I don't know what else to do.") (evidence E14) (turn 14))))
