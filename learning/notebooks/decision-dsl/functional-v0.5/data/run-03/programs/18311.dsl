(decision donation-18311
  (uses pfg-donation-v4)
  (events
    (event (asks-for-some persuader helping-children-abroad) (words "how much would you like to donate?") (evidence E4) (turn 3))
    (event (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now?") (evidence E23) (turn 15))
    (event (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now?") (evidence E33) (turn 19)))
  (states
    (state (moved-by-need person helping-children-abroad) (words "That sounds horrible.") (evidence E17) (turn 12) (hypothesis "a polite response to the report of violence, not being moved by the need")))
  (preferences
    (preference (values person helping-children) (words "I like kids.") (evidence E7) (turn 6))
    (preference (values person helping-children) (words "I appreciate any organization that strives to make lives better for children in need.") (evidence E22) (turn 14))
    (preference (moves-action-later person donate-all) (words "To be honest, at this point I think that I'll be holding off until I check out the website a little more.") (evidence E25) (turn 16) (because (requires person researched) (contributes-regularly person helping-children)))
    (preference (moves-action-later person donate-a-little) (words "To be honest, at this point I think that I'll be holding off until I check out the website a little more.") (evidence E25) (turn 16) (because (requires person researched) (contributes-regularly person helping-children)))
    (preference (requires person researched) (words "Like I said, I already donate to other children's organizations, and feel that I need to do a bit more research before adding another one.") (evidence E26) (turn 16))
    (preference (requires person researched) (words "I just feel like I need to research this one further before committing.") (evidence E31) (turn 18)))
  (statements
    (choice give-nothing (words "$0 for today.") (evidence E34) (turn 20))
    (reason (for E34) (contributes-regularly person helping-children) (words "Like I said, I already donate to other children's organizations, and feel that I need to do a bit more research before adding another one.") (evidence E26) (turn 16))
    (reason (for E34) (requires person researched) (words "I appreciate what you're trying to do, but at this point I feel like I need more information.") (evidence E35) (turn 20))
    (judgment (approves person helping-children-abroad) (words "That seems to be a good cause.") (evidence E10) (turn 8))
    (claim (contributes-regularly person helping-children) (words "The thing is that I already donate to CHOC on a regular basis.") (evidence E11) (turn 8))
    (claim (contributes-regularly person helping-children) (words "Like I said, I donate to a lot of children's organizations.") (evidence E30) (turn 18))))
