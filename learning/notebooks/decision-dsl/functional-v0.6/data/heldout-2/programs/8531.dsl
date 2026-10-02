(decision donation-8531
  (uses discovered-v1)
  (events
    (event (asks-about person persuader-giving) (words "Do you donate to them?") (evidence E6) (turn 8))
    (event (has-given-to person charity) (words "I did last year after the devastating hurricanes that hit the south.") (evidence E7) (turn 10))
    (event (asks-for-some persuader helping-children-abroad) (words "You are able to donate a portion of your earning from this to Save the Children if they interest you.") (evidence E3) (turn 11) (hypothesis "the words may instead be read as (asks-for persuader donate-a-little)") (alternative (asks-for persuader donate-a-little)))
    (event (claims-effective persuader donate-a-little) (words "Any little bit helps...if everyone gives even 10 cents, that adds up.") (evidence E11) (turn 13))
    (event (asks-for persuader donate-a-little) (words "Any little bit helps...if everyone gives even 10 cents, that adds up.") (evidence E11) (turn 13) (hypothesis "the words may instead be read as (asks-for-some persuader helping-children-abroad)") (alternative (asks-for-some persuader helping-children-abroad)))
    (event (asks-about person persuader-giving) (words "What would you do?") (evidence E12) (turn 14))
    (event (appeals-to persuader tax-deduction) (words "Especially since it's tax deductible.") (evidence E13) (turn 15))
    (event (appeals-to persuader tax-deduction) (words "Yeah and making small donations throughout the year adds up...makes a good tax deduction.") (evidence E17) (turn 17))
    (event (claims-effective persuader helping-children-abroad) (words "Over 80% of it goes directly to helping the children.") (evidence E20) (turn 19)))
  (states
    (state (knows-of person helping-children-abroad) (words "I think that I have seen ads on tv for it.") (evidence E4) (turn 6))
    (state (feels-good-about person helping-children-abroad) (words "I am happy to support a good cause, and 80% seems like a pretty substantial portion of the actual pool of donations.") (evidence E21) (turn 20)))
  (beliefs
    (belief (knows-benefit person tax-deduction) (words "I do forget that I can deduct charitable contributions.") (evidence E14) (turn 16)))
  (preferences
    (preference (considers person donate-a-little) (words "Hmm, I am not sure if I will do that.") (evidence E9) (turn 12))
    (preference (considers person donate-a-little) (words "I am thinking I may donate a little.") (evidence E15) (turn 16)))
  (habits
    (habit (seldom-gives person charity) (words "I donate occasionally.") (evidence E8) (turn 10) (hypothesis "'occasionally' may mean giving now and then as a regular pattern, not seldom")))
  (biases
    (bias (anchors-on person persuader) (words "I believe that I will donate ten cents.") (evidence E19) (turn 18) (hypothesis "the ten cents may be their own small figure, chosen without taking the persuader's '10 cents' (turn 13) as the anchor")))
  (statements
    (choice donate-a-little (words "I believe that I will donate ten cents.") (evidence E18) (turn 18))
    (judgment (approves person helping-children-abroad) (words "Yes, I think they do a lot of good.") (evidence E5) (turn 8))
    (judgment (doubts person donate-a-little) (words "It is tough to know if a little bit would make any difference.") (evidence E10) (turn 12))
    (judgment (approves person helping-children-abroad) (words "I am happy to support a good cause, and 80% seems like a pretty substantial portion of the actual pool of donations.") (evidence E21) (turn 20))))
