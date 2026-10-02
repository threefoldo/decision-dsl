(decision donation-17634
  (uses discovered-v1)
  (events
    (event (has-given-to person charity) (words "Yes I have donated to multiple charities.") (evidence E3) (turn 4))
    (event (asks-for-some persuader helping-children-abroad) (words "Do you want to donate in today's charity?") (evidence E1) (turn 5))
    (event (asks-about person helping-children-abroad) (words "what is the charity that you are asking me to donate to?") (evidence E4) (turn 6))
    (event (asks-about person helping-children-abroad) (words "yes that would be helpful") (evidence E5) (turn 8))
    (event (answers persuader person helping-children-abroad) (words "this is a charity that helps children around the world and in USA, they help millions of children every year, they put them in school, buy them food and clothes. find them a shelter") (evidence E6) (turn 9))
    (event (asks-about person use-of-proceeds) (words "Do all the proceeds go to the children?") (evidence E8) (turn 10))
    (event (answers persuader person use-of-proceeds) (words "the majority goes to the children and helps them, they are very transparent about their finances.") (evidence E9) (turn 11))
    (event (answered-satisfactorily person use-of-proceeds) (words "That makes sense.") (evidence E10) (turn 12))
    (event (asks-about person volunteering) (words "Do you know if they have locations where people can volunteer?") (evidence E11) (turn 12))
    (event (asks-for-some persuader helping-children-abroad) (words "what about the donation? what you think=?") (evidence E12) (turn 13))
    (event (asks-about persuader reason-for-refusal) (words "i really think that you will help some children with your donation. why you dont want to donate? is there a specific reason?") (evidence E15) (turn 15))
    (event (has-given-to person helping-children) (words "Also I volunteered for a charity that made care packages of food for kids to take home to their families.") (evidence E19) (turn 18)))
  (preferences
    (preference (requires person verified-by-own-research) (words "I think they are great as long as I have researched them to make sure the proceeds are actually going to what they say they are going to.") (evidence E2) (turn 2) (hypothesis "said of charities in general at turn 2, before this charity was named; the words do not yet say this gift lacks the property (it does by turn 14-16)"))
    (preference (moves-action-later person donate-a-little) (words "I dont think I am going to donate today but I will keep the name of the charity in case I decide to donate on another day") (evidence E13) (turn 14))
    (preference (moves-action-later person donate-all) (words "I dont think I am going to donate today but I will keep the name of the charity in case I decide to donate on another day") (evidence E13) (turn 14))
    (preference (values person helping-dogs) (words "I am a big dog fan so anything to help dogs find a family.") (evidence E18) (turn 18) (hypothesis "answers 'which charity do you like most?': may be a ranking, (puts-first person helping-dogs), which would rule out the options serving children")))
  (habits
    (habit (researches-first person charity) (words "Like I said before I like to take the time to research the charity  before I donate") (evidence E17) (turn 16)))
  (goals
    (goal (aims-at person research-recipient) (words "Yes I will do the research") (evidence E21) (turn 20)))
  (actions
    (action (does person asks-persuader-choice) (words "did you donate?") (evidence E22) (turn 20)))
  (statements
    (choice give-nothing (words "I dont think I am going to donate today") (evidence E14) (turn 14))
    (reason (for E14) (requires person verified-by-own-research) (words "Like I said before I like to take the time to research the charity  before I donate, so I would want to do some reasearch before just agreeing to donate.") (evidence E16) (turn 16))
    (reason (for E14) (researches-first person charity) (words "Like I said before I like to take the time to research the charity  before I donate") (evidence E17) (turn 16))
    (judgment (approves person helping-children-abroad) (words "wow that sounds like a really good charity.") (evidence E7) (turn 10))
    (claim (moves-action-later person donate-a-little) (by persuader) (words "i hoped you would give some money to this charity but for the moment you want to research.") (evidence E20) (turn 19))
    (claim (moves-action-later person donate-all) (by persuader) (words "i hoped you would give some money to this charity but for the moment you want to research.") (evidence E20) (turn 19))))
