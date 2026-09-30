(decision donation-18311
  (uses pfg-donation-v3)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (asks-about person uses-of-funds) (words "What does the money go toward?") (evidence E13) (turn 12))
    (fact (requires person researched-by-person) (words "I just feel like I need to research this one further before committing. I hope you understand.") (evidence E20) (turn 18))
    (fact (contributes-regularly person helping-children) (words "The thing is that I already donate to CHOC on a regular basis.") (evidence E8) (turn 8))
    (fact (moves-action-later person donate-all) (words "To be honest, at this point I think that I'll be holding off until I check out the website a little more.") (evidence E16) (turn 16))
    (fact (moves-action-later person donate-a-little) (words "To be honest, at this point I think that I'll be holding off until I check out the website a little more.") (evidence E16) (turn 16))
    (fact (values person helping-children) (words "I like kids. Can you tell me more about what they do?") (evidence E5) (turn 6))
    (fact (moved-by-need person helping-children-abroad) (words "That sounds horrible.") (evidence E11) (turn 12))
    (fact (rejects person persuader) (words "I don't spend much on useless stuff.") (evidence E19) (turn 18)))
  (targets
    (target give-nothing (words "$0 for today.") (evidence E21) (turn 20)))
  (statements
    (approval (approves person helping-children-abroad) (words "That seems to be a good cause.") (evidence E7)))
  (answer-with most-specific-chain))
