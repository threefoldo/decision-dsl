(decision donation-7599
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "I'm a mother myself, so children all over the world are very important to me.") (evidence E9))
    (fact (moved-by-need person helping-children) (words "being reminded that there's kids out there less fortunate just strikes my heart.") (evidence E13))
    (fact (values person helping-children) (words "I sure hope someday we can accomplish a safe well-being for all the children and innocent people in this world.") (evidence E14))
    (fact (asks-about person what-the-charity-does) (words "What do they do to help?") (evidence E5))
    (fact (asks-for-some persuader charity) (words "would you considering donating to them?") (evidence E7))
    (fact (asks-about person what-the-task-is) (words "Do you know what exactly we are supposed to be discussing in this chat? I'm a little lost.") (evidence E2))
    (fact (offers-to-match persuader) (words "so very generous of you! I will do the same.") (evidence E11) (hypothesis "'I will do the same' may only say the persuader will also donate, not add as much as the person gives; it came after the choice"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "Yes I would.") (evidence E8) (turn 10))
    (target donate-all (words "I'd like to donate my whole earnings from this HIT, which I suppose is $2 if I'm reading this correctly.") (evidence E10) (turn 10)))
  (answer-with most-specific-chain))
