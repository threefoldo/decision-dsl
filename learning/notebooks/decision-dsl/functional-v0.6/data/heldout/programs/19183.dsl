(decision donation-19183
  (uses discovered-v1)
  (events
    (event (takes persuader donate-a-little) (words "86% goes to program services. I'm going to donate $1 of my earnings on this HIT.") (evidence E10) (turn 17)))
  (events
    (event (asks-about person task-procedure) (words "Interested in how this is going to work.") (evidence E2) (turn 4))
    (event (asks-for-some persuader helping-children-abroad) (words "Well, I'm here to talk about Save the Children. It's a charity.") (evidence E1) (turn 5))
    (event (asks-about person helping-children-abroad) (words "What exactly does the charity do to save children?") (evidence E3) (turn 6))
    (event (asks-about person helping-children-abroad) (words "So it's not an aid-type of charity, but more like legal work?") (evidence E4) (turn 8))
    (event (asks-about person helping-children-abroad) (words "So it sends food and books to these countries?") (evidence E5) (turn 10))
    (event (asks-about person charity-rating) (words "So Charity Navigator gives it a good rating?") (evidence E6) (turn 12))
    (event (asks-about person use-of-proceeds) (words "What percentage of donations go to the actual countries then?") (evidence E8) (turn 14))
    (event (asks-about person use-of-proceeds) (words "Also curious how much they gave out in past year or so.") (evidence E9) (turn 16))
    (event (answers persuader person use-of-proceeds) (words "86% goes to program services. I'm going to donate $1 of my earnings on this HIT.") (evidence E10) (turn 17))
    (event (asks-about person helping-children-abroad) (words "What countries have they given money too?") (evidence E11) (turn 18))
    (event (asks-for persuader donate-a-little) (words "Think about donating a little bit of your HIT.  50 cents?") (evidence E14) (turn 21))
    (event (answers persuader person well-spent) (words "I assure you it is. I know it isn't much. I can't afford to give a whole lot either, but the cause matters to me.") (evidence E17) (turn 23)))
  (states
    (state (means-limited persuader money) (words "I assure you it is. I know it isn't much. I can't afford to give a whole lot either, but the cause matters to me.") (evidence E17) (turn 23)))
  (beliefs
    (belief (has-alternatives person charity) (words "There are a lot of causes out there.") (evidence E20) (turn 24)))
  (preferences
    (preference (requires person low-overhead) (words "Don't want to support one that spends a lot on administrative or fundraising costs.") (evidence E7) (turn 12) (hypothesis "a general want; the words do not say this charity lacks it, and the persuader says at turn 13 it does not spend a lot on administration"))
    (preference (moves-action-later person donate-a-little) (words "I'll probably look in to the charity a little more before deciding to donate.") (evidence E12) (turn 20))
    (preference (moves-action-later person donate-all) (words "I'll probably look in to the charity a little more before deciding to donate.") (evidence E12) (turn 20))
    (preference (requires person well-spent) (words "but I like to make sure any money I give is well spent.") (evidence E16) (turn 22) (hypothesis "said of 'any money I give'; the words do not say this gift lacks it, though the deferral that follows suggests it is not yet shown"))
    (preference (values persuader helping-children-abroad) (words "I assure you it is. I know it isn't much. I can't afford to give a whole lot either, but the cause matters to me.") (evidence E17) (turn 23))
    (preference (moves-action-later person donate-a-little) (words "Like I said, I might donate something down the road.") (evidence E19) (turn 24))
    (preference (moves-action-later person donate-all) (words "Like I said, I might donate something down the road.") (evidence E19) (turn 24)))
  (statements
    (choice give-nothing (words "Like I said, I might donate something down the road.") (evidence E18) (turn 24))
    (choice donate-a-little (by persuader) (words "86% goes to program services. I'm going to donate $1 of my earnings on this HIT.") (evidence E10) (turn 17))
    (reason (for E18) (requires person well-spent) (words "but I like to make sure any money I give is well spent.") (evidence E16) (turn 22))
    (reason (for E18) (has-alternatives person charity) (words "There are a lot of causes out there.") (evidence E20) (turn 24))
    (judgment (doubts person donate-a-little) (words "50 cents isn't going to help much") (evidence E15) (turn 22))))
