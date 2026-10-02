(decision donation-14979
  (uses discovered-v1)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "are you going to donate HIT money to Save the Children?") (evidence E1) (turn 1))
    (event (asks-about person recipient) (words "Do you have information about the organization?") (evidence E4) (turn 2))
    (event (asks-for persuader donate-a-little) (words "so $1 it is.") (evidence E14) (turn 11))
    (event (asks-about person persuader-gift) (words "That sound good. So each of us will donate $1?") (evidence E15) (turn 12))
    (event (asks-about person asker-motive) (words "how did you learn about this particular charity?") (evidence E16) (turn 14))
    (event (asks-about person asker-motive) (words "So many charities just wondering what drew you to this one") (evidence E17) (turn 16)))
  (states
    (state (knows-little-about person helping-children-abroad) (words "I am not sure what Save the children is.") (evidence E3) (turn 2))
    (state (worries-too-little persuader donate-a-little) (words "that sounds like a nominal amount.  are you sure?") (evidence E11) (turn 9))
    (state (hopes-effective person donate-a-little) (words "yes but hopefully this helps some") (evidence E20) (turn 20)))
  (beliefs
    (belief (distrusts persuader charity) (words "it's hard to tell, given all the corruption one hears about with charities - even the red cross, but ... you gotta trust someone sometime") (evidence E19) (turn 19) (hypothesis "the persuader voices the corruption heard of in charities; other reading: 'you gotta trust someone sometime' withdraws the distrust in the same breath")))
  (habits
    (habit (holds-choice person) (words "Yes unfortunately I am financially strapped and its 50%") (evidence E13) (turn 10)))
  (actions
    (action (does person looks-up) (words "Ill check out the link quickly") (evidence E5) (turn 4))
    (action (does person looks-up) (words "Yes i saw the info about Hurricane Harvey.") (evidence E6) (turn 6)))
  (statements
    (choice (one-of donate-all donate-a-little) (words "so yes I will donate as we know first hand") (evidence E8) (turn 6))
    (choice donate-a-little (words "I will donate $1") (evidence E9) (turn 8))
    (choice donate-a-little (words "That sound good. So each of us will donate $1?") (evidence E15) (turn 12))
    (reason (for E8) (life-event person hurricane) (words "It our katrina anniversary today") (evidence E7) (turn 6))
    (reason (for E8) (knows-need person disaster-relief) (words "so yes I will donate as we know first hand") (evidence E8) (turn 6))
    (reason (for E8) (moved-by-need person helping-children) (words "so yes I will donate as we know first hand") (evidence E8) (turn 6))
    (reason (for E9) (means-limited person money) (words "Yes unfortunately I am financially strapped and its 50%") (evidence E12) (turn 10))
    (judgment (approves person helping-children-abroad) (words "They seem like they do a good work") (evidence E18) (turn 18))
    (judgment (doubts person helping-children-abroad) (words "yes but hopefully this helps some") (evidence E20) (turn 20))))
