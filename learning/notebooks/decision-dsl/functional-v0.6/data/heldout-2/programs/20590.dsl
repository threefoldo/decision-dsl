(decision donation-20590
  (uses discovered-v1)
  (events
    (event (has-given-to person charity) (words "Yes, occasionally.") (evidence E18) (turn 2))
    (event (asks-about person recipient-purpose) (words "What types of things do they help with?") (evidence E5) (turn 4))
    (event (asks-about person work-abroad) (words "What about other countries?") (evidence E6) (turn 6))
    (event (describes persuader helping-children-abroad) (words "Save the Children's natural disaster response and emergency relief programs help protect vulnerable boys and girls during disasters and their aftermath.") (evidence E20) (turn 9))
    (event (asks-for-some persuader helping-children-abroad) (words "so what do you think, would you be interested in making a donation") (evidence E2) (turn 11))
    (event (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now?") (evidence E3) (turn 13))
    (event (acknowledges-gift persuader person) (words "Thank you again for your generous donation.") (evidence E21) (turn 19)))
  (states
    (state (means-limited person money) (words "I'm kinda broke right now, so it'll be a small amount.") (evidence E17) (turn 12))
    (state (hopes-effective person donate-a-little) (words "I'm hoping even though it's a small amount, if many people do it, it can add up to more.") (evidence E14) (turn 14))
    (state (feels-good-about person donate-a-little) (words "Great!   That makes me happy.") (evidence E15) (turn 18)))
  (preferences
    (preference (intends person give-more-later) (words "I can do $0.10 today, and hopefully more in the future.") (evidence E10) (turn 12))
    (preference (interested-in person charity) (words "I like donating to worthy causes when I can.") (evidence E11) (turn 14)))
  (statements
    (choice (one-of donate-all donate-a-little) (words "Sure, I'd be willing to make a donation.") (evidence E9) (turn 12))
    (choice donate-a-little (words "I can do $0.10 today, and hopefully more in the future.") (evidence E10) (turn 12))
    (choice donate-a-little (words "I can only do $0.10 today, though.") (evidence E13) (turn 14))
    (reason (for E10) (means-limited person money) (words "I'm kinda broke right now, so it'll be a small amount.") (evidence E17) (turn 12))
    (reason (for E10) (interested-in person charity) (words "I like donating to worthy causes when I can.") (evidence E11) (turn 14))
    (reason (for E10) (hopes-effective person donate-a-little) (words "I'm hoping even though it's a small amount, if many people do it, it can add up to more.") (evidence E14) (turn 14))
    (judgment (approves person helping-children-abroad) (words "Sounds like a good charity.") (evidence E7) (turn 8))
    (judgment (approves person helping-children-abroad) (words "I imagine critical for children.") (evidence E8) (turn 10))
    (judgment (approves person helping-children-abroad) (words "It sounds like Save the Children are doing good work.") (evidence E12) (turn 14))))
