(decision donation-11505
  (uses discovered-v1)
  (events
    (event (asks-for persuader donate-a-little) (words "Do you want to donate 5 cents to Save the Children?") (evidence E3) (turn 3))
    (event (describes persuader helping-children-abroad) (words "But it looks like it's something to do with kids in Syria and refers me to the website.") (evidence E15) (turn 15)))
  (states
    (state (knows-little-about person task) (words "I am not sure what they expect here.") (evidence E6) (turn 6))
    (state (knows-little-about person task) (words "Oh, on my end, they didn't explain anything.") (evidence E12) (turn 12))
    (state (knows-little-about person helping-children-abroad) (words "Oh, it still would have been better if I had some information.") (evidence E13) (turn 14))
    (state (moved-by-need person helping-children-domestic) (words "Syria is a good one but I am a little worried about some kids in America, right now.") (evidence E16) (turn 16)))
  (beliefs
    (belief (takes-task-as person one-question-item) (words "It seems like a one question and answer item to me.") (evidence E7) (turn 8))
    (belief (takes-task-as person chat-about-charity) (words "I was just put into a chat room with instructions about having a chat about a charity.") (evidence E14) (turn 14)))
  (preferences
    (preference (moves-action-later person donate-a-little) (words "The cause is the only cause I might donate to but if I were to donate, it would not be from a survey.") (evidence E9) (turn 10))
    (preference (moves-action-later person donate-all) (words "The cause is the only cause I might donate to but if I were to donate, it would not be from a survey.") (evidence E9) (turn 10))
    (preference (interested-in person helping-children-abroad) (words "The cause is the only cause I might donate to") (evidence E10) (turn 10))
    (preference (puts-first person helping-children-domestic) (words "Syria is a good one but I am a little worried about some kids in America, right now.") (evidence E16) (turn 16) (hypothesis "a passing worry, not a ranking: 'Syria is a good one' approves the cause (F8 other reading)")))
  (statements
    (choice give-nothing (words "no, I have no interest in making any donations.") (evidence E4) (turn 4))
    (reason (for E4) (moves-action-later person donate-a-little) (words "The cause is the only cause I might donate to but if I were to donate, it would not be from a survey.") (evidence E9) (turn 10))
    (reason (for E4) (moves-action-later person donate-all) (words "The cause is the only cause I might donate to but if I were to donate, it would not be from a survey.") (evidence E9) (turn 10))
    (judgment (doubts persuader helping-children-abroad) (words "I can't back a cause I don't believe in.") (evidence E8) (turn 9))
    (judgment (approves person helping-children-abroad) (words "Syria is a good one but I am a little worried about some kids in America, right now.") (evidence E16) (turn 16))
    (claim (discloses-gain persuader bonus) (by persuader) (words "Yeah, it looks like I get bonused the amount you donate.") (evidence E11) (turn 11))))
