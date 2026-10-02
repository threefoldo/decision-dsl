(decision donation-7843
  (uses discovered-v1)
  (events
    (event (takes persuader donate-a-little) (words "Yes, that is agreeable, but don't hang up yet.") (evidence E21) (turn 21))
    (event (takes persuader donate-a-little) (words "I promise you I'm donating per your request. Thank you for helping Save the Children.") (evidence E23) (turn 23)))
  (events
    (event (has-given-to person helping-children) (words "I also like Make A Wish Foundation.  i have donated there a few times") (evidence E9) (turn 8))
    (event (asks-for-some persuader helping-children-abroad) (words "Would you be interested in donating to Save the Children.") (evidence E2) (turn 9))
    (event (asks-for-some persuader helping-children-abroad) (words "Is there a chance you would make a donation to Save the Children today?") (evidence E3) (turn 15))
    (event (asks-for persuader donate-a-little) (words "It can be a small amount such as ten cents, up to $2. Your donation will be directly deducted from your task payment.") (evidence E4) (turn 15) (hypothesis "the words may instead be read as (asks-for persuader donate-all)") (alternative (asks-for persuader donate-all)))
    (event (proposes-instead person childhood-cancer-care) (words "Would you be willing to do the same?") (evidence E15) (turn 16))
    (event (proposes-instead person childhood-cancer-care) (words "So, can we both agree to donate a portion of our task payment to St Jude?") (evidence E17) (turn 18))
    (event (says-unavailable persuader childhood-cancer-care) (words "I believe this task is for Save the Children only.") (evidence E18) (turn 19))
    (event (acknowledges-gift persuader person) (words "I promise you I'm donating per your request. Thank you for helping Save the Children.") (evidence E23) (turn 23)))
  (states
    (state (feels-good-about person decision-reached) (words "Ok.  I'm glad we came to this decision.") (evidence E22) (turn 22)))
  (beliefs
    (belief (knows-need person childhood-cancer-care) (words "If it wasnt for donations being made, my cousin might not be here today.") (evidence E11) (turn 10))
    (belief (believes-depends-on-gifts person childhood-cancer-care) (words "St Jude runs on  donations made by people like you and I.") (evidence E13) (turn 14)))
  (preferences
    (preference (puts-first person childhood-cancer-care) (words "i honestly prefer St Jude.") (evidence E10) (turn 10) (because (knows-need person childhood-cancer-care)))
    (preference (values person childhood-cancer-care) (words "Childhood cancer is something that I believe is worth fighting for.") (evidence E12) (turn 12))
    (preference (puts-first person childhood-cancer-care) (words "I would prefer to donate to St Jude at this time.") (evidence E14) (turn 16) (hypothesis "a refusal of this ask (give-nothing) rather than only a ranking"))
    (preference (conditions-on person asker-gives-too) (words "If that is the case then i will donate $0.20 of my task payment to that charity if you will do the same.") (evidence E19) (turn 20)))
  (habits
    (habit (contributes-regularly person charity) (words "yes  i do.") (evidence E6) (turn 4))
    (habit (contributes-regularly person helping-children) (words "i like donating to St Jude.") (evidence E7) (turn 6) (hypothesis "a liking for giving to one children's hospital; that they give to it regularly is not said")))
  (relations
    (relation (related-to person childhood-cancer-care family-member-treated) (words "i have a cousin that was treated in memphis at one of their hospitals") (evidence E8) (turn 6)))
  (statements
    (choice donate-a-little (words "If that is the case then i will donate $0.20 of my task payment to that charity if you will do the same.") (evidence E19) (turn 20))
    (choice donate-a-little (by persuader) (words "Yes, that is agreeable, but don't hang up yet.") (evidence E21) (turn 21))
    (choice donate-a-little (by persuader) (words "I promise you I'm donating per your request. Thank you for helping Save the Children.") (evidence E23) (turn 23))
    (reason (for E19) (says-unavailable persuader childhood-cancer-care) (words "I believe this task is for Save the Children only.") (evidence E18) (turn 19))
    (reason (for E19) (conditions-on person asker-gives-too) (words "If that is the case then i will donate $0.20 of my task payment to that charity if you will do the same.") (evidence E19) (turn 20))))
