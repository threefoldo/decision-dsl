(decision donation-14810
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (has-given-to person helping-children) (words "Yes I have, though I'm wary of doing so currently") (evidence E5))
    (fact (puts-first person direct-action) (words "Like I said, I'm more of the opinion action is the better choice.") (evidence E11))
    (fact (doubts-effect person donate-all) (words "We allow this travesty to continue and think throwing money at it will help. It wont.") (evidence E12))
    (fact (doubts-effect person donate-a-little) (words "We allow this travesty to continue and think throwing money at it will help. It wont.") (evidence E12))
    (fact (asks-for-some persuader helping-children-abroad) (words "I really wish you would donate something any amount helps.") (evidence E14))
    (fact (rejects person request) (words "I wish you would come along with us next weekend to Oklahoma and help build the Community Center we are working on, any amount helps.") (evidence E15))
    (fact (holds-choice person) (words "I wish you would come along with us next weekend to Oklahoma and help build the Community Center we are working on, any amount helps.") (evidence E15))
    (fact (takes-task-as person personality-interaction-study) (words "I thought this was going to be some active participant study on interaction between conflicting personalities or something like that. I'll play along though.") (evidence E3) (hypothesis "'I'll play along though' may mean the person accepted the decision posed, so the other reading of the task no longer stands"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target give-nothing (words "I don't believe I will donate anything. $0.") (evidence E13) (turn 18)))
  (answer-with most-specific-chain))
