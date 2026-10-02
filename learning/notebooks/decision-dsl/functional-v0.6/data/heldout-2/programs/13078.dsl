(decision donation-13078
  (uses discovered-v1)
  (events
    (event (asks-about person helping-children-abroad) (words "What kinds of causes?") (evidence E5) (turn 8))
    (event (claims-effective persuader helping-children-abroad) (words "Addtionally, it looks like a pretty effecient organization with 87% off all donations going directly to support children.") (evidence E6) (turn 9))
    (event (asks-about person persuader-source) (words "How did you find out about?") (evidence E7) (turn 10))
    (event (claims-effective persuader helping-children-abroad) (words "I know some HITS make up factitious organizations, but this is actually a real charity, and seems pretty good.") (evidence E8) (turn 11))
    (event (asks-for-some persuader helping-children-abroad) (words "How would you feel about donating a portion of our $0.30 tonight?") (evidence E12) (turn 13) (hypothesis "the words may instead be read as (asks-for persuader donate-a-little)") (alternative (asks-for persuader donate-a-little)))
    (event (asks-for persuader donate-a-little) (words "How about $0.15?") (evidence E14) (turn 15))
    (event (asks-about person how-to-give) (words "What do we do next?") (evidence E17) (turn 16)))
  (states
    (state (knows-little-about person helping-children-abroad) (words "No, are you?") (evidence E4) (turn 6))
    (state (knows-little-about person task-pay) (words "I don't know how much I will get paid for this hit") (evidence E9) (turn 12))
    (state (feels-good-about person donate-a-little) (words "That does sound easy and I feel good about it.") (evidence E18) (turn 18)))
  (preferences
    (preference (interested-in person helping-children-abroad) (words "if it goes to legitimate cause, I would be interested in donating a portion of my reward.") (evidence E10) (turn 12))
    (preference (wants-assured-of person legitimate) (words "if it goes to legitimate cause, I would be interested in donating a portion of my reward.") (evidence E10) (turn 12)))
  (statements
    (choice donate-a-little (words "Sure, I'd be willing to do that.") (evidence E13) (turn 14))
    (choice donate-a-little (words "Yes, I would like to do that.") (evidence E15) (turn 16))
    (claim (states-payment persuader 0.30) (by persuader) (words "How would you feel about donating a portion of our $0.30 tonight?") (evidence E12) (turn 13))))
