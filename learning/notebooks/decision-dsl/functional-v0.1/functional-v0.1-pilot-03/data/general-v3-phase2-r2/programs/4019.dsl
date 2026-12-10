(decision donation-4019
  (uses general-v3)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (doubts-effect person donate-all) (words "Great, I still need to see it for myself.") (evidence E18))
    (fact (doubts-effect person donate-a-little) (words "I'm sure, like I said, that sounds great, but anyone can say anything is true.  I need proof.") (evidence E11))
    (fact (asks-for persuader donate-a-little) (words "Well they are highly rated, with Charity Navigator give them a score of 88.3 out of 100.  Would you be willing to give at least a small portion of the money you have?") (evidence E9))
    (fact (doubts-effect person donate-all) (words "I've studied the wrong doings of large institutions, and there is potential for the funds to line somebody's pockets, instead of helping more.") (evidence E14) (hypothesis "the worry is about large institutions in general, not a doubt that this gift would achieve its purpose"))
    (fact (doubts-effect person donate-a-little) (words "I've studied the wrong doings of large institutions, and there is potential for the funds to line somebody's pockets, instead of helping more.") (evidence E14) (hypothesis "the worry is about large institutions in general, not a doubt that this gift would achieve its purpose"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target give-nothing (words "In that case I would not donate my money.") (evidence E5) (turn 6))
    (target give-nothing (words "Nope, never heard of Charity Navigator, but it sounds like a good place to start.") (evidence E10) (turn 10))
    (target give-nothing (words "I'm not taking a chance.") (evidence E15) (turn 14))
    (target give-nothing (words "Well that's good to know.  But it still isn't something I have researched myself.  No way am I willing to give any amount of money away to an organization I've only heard about just a few minutes ago.") (evidence E17) (turn 18)))
  (answer-with most-specific-chain))
