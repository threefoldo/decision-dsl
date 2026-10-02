(decision donation-20771
  (uses discovered-v1)
  (events
    (event (asks-about person donation-request) (words "So what is this donation agreement I see listed?") (evidence E2) (turn 4))
    (event (asks-about persuader person-giving) (words "do you donate for the children") (evidence E12) (turn 9) (hypothesis "the words may instead be read as (asks-for-some persuader helping-children-abroad)") (alternative (asks-for-some persuader helping-children-abroad)))
    (event (has-given-to person helping-children) (words "I have personally never donated to this charity, but I did volunteer for UNICEF when I was a kid.") (evidence E10) (turn 10) (hypothesis "the words may instead be read as (has-given-to person charity)") (alternative (has-given-to person charity)))
    (event (gave-example persuader charity) (words "yes i donate with my family every christmas") (evidence E13) (turn 13))
    (event (points-to-need persuader helping-children-abroad) (words "very nice the children are necessary") (evidence E14) (turn 15))
    (event (leaves-undecided person) (words "Maybe I will bump into you again in the near future.") (evidence E8) (turn 20)))
  (states
    (state (knows-of person helping-children-abroad) (words "I have heard about Save The Children before.") (evidence E9) (turn 8)))
  (beliefs
    (belief (thinks-automated person persuader) (words "Ah I see, so this is a bot and not a real person!") (evidence E3) (turn 6)))
  (habits
    (habit (contributes-regularly person charity) (words "I donate to the Salvation Army every now and then when they are around.") (evidence E11) (turn 14) (hypothesis "'every now and then when they are around' is occasional giving, not regular")))
  (actions
    (action (does person changes-subject) (words "Definitely, so where are you from?") (evidence E6) (turn 16))
    (action (does person ends-conversation) (words "Same here, well hey listen it was nice chatting with you.") (evidence E7) (turn 20)))
  (statements
    (judgment (approves person helping-children-abroad) (words "From all that I have heard it is a good charity.") (evidence E4) (turn 8))))
