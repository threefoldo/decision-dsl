(decision donation-18311
  (uses pfg-donation-v4)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "how much would you like to donate?") (evidence E4) (turn 3))
    (event (asks-about person use-of-funds) (words "What exactly will I be donating my money toward?") (evidence E5) (turn 4))
    (event (asks-about person recipient-work) (words "Can you tell me more about what they do?") (evidence E8) (turn 6))
    (event (asks-about person recipient-work) (words "Is there anything more you can tell me about this particular business?") (evidence E12) (turn 8))
    (event (asks-about person recipient-age) (words "Do you know how long the company has been around?") (evidence E15) (turn 10))
    (event (asks-about person recipient-work) (words "I guess I'm just wondering what exactly the business does to give these kids better lives.") (evidence E18) (turn 12))
    (event (asks-about person use-of-funds) (words "What does the money go toward?") (evidence E19) (turn 12))
    (event (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now?") (evidence E23) (turn 15))
    (event (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now?") (evidence E33) (turn 19)))
  (preferences
    (preference (values person helping-children) (words "I like kids.") (evidence E7) (turn 6))
    (preference (moved-by-need person helping-children) (words "That sounds horrible.") (evidence E17) (turn 12) (hypothesis "a polite response to the persuader's report, not a feeling that moves them (step 3 F9 hypothesis)"))
    (preference (values person helping-children) (words "I appreciate any organization that strives to make lives better for children in need.") (evidence E22) (turn 14))
    (preference (moves-action-later person donate-all) (words "To be honest, at this point I think that I'll be holding off until I check out the website a little more.") (evidence E25) (turn 16))
    (preference (moves-action-later person donate-a-little) (words "To be honest, at this point I think that I'll be holding off until I check out the website a little more.") (evidence E25) (turn 16))
    (preference (rejects person persuader) (words "I don't spend much on useless stuff.") (evidence E29) (turn 18))
    (preference (moves-action-later person donate-all) (words "I just feel like I need to research this one further before committing.") (evidence E31) (turn 18))
    (preference (moves-action-later person donate-a-little) (words "I just feel like I need to research this one further before committing.") (evidence E31) (turn 18)))
  (habits
    (habit (contributes-regularly person helping-children) (words "The thing is that I already donate to CHOC on a regular basis.") (evidence E11) (turn 8))
    (habit (contributes-regularly person helping-children) (words "Like I said, I already donate to other children's organizations, and feel that I need to do a bit more research before adding another one.") (evidence E26) (turn 16))
    (habit (contributes-regularly person helping-children) (words "Like I said, I donate to a lot of children's organizations.") (evidence E30) (turn 18)))
  (statements
    (choice give-nothing (words "$0 for today.") (evidence E34) (turn 20))
    (approval (approves person helping-children-abroad) (words "That seems to be a good cause.") (evidence E10) (turn 8))))
