(decision donation-12078
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (requires person local) (words "I would prefer to donate to a charity that helps children in my local area, thank you") (evidence E10))
    (fact (rejects person persuader) (words "Oh so you are a chatbot.") (evidence E7) (hypothesis "a remark about how the persuader writes, with no rejection of what the persuader offers"))
    (fact (asks-about person persuader-gift) (words "How much will YOU donate?") (evidence E17))
    (fact (offers-to-match persuader) (words "I will match your donation if that helps you decide.") (evidence E12))
    (fact (rejects person starvation-appeal) (words "I think that is a very insensitive and sensationalist thing to say") (evidence E15))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target give-nothing (words "I would like to donate 0 as I'm not sure what charity the money would go to, and prefer to pick my own charity.") (evidence E8) (turn 12))
    (target give-nothing (words "I would like to donate 0") (evidence E11) (turn 16))
    (target give-nothing (words "I have decided, I would donate $0") (evidence E13) (turn 18))
    (target donate-a-little (words "I will donate .01") (evidence E20) (turn 26)))
  (answer-with most-specific-chain))
