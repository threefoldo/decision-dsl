(decision donation-19288
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (has-given-to person helping-children) (words "Yes I have. I've donated to the charity before.") (evidence E4))
    (fact (asks-for persuader donate-a-little) (words "Would you consider making a small donation to them?") (evidence E6))
    (fact (asks-about person how-to-complete) (words "Is there anything I need to do to make it official.") (evidence E13))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target donate-a-little (words "Sure. I would consider donating. I would donate 40 cents.") (evidence E7) (turn 12))
    (target (one-of donate-all donate-a-little) (words "Cool I agree to the donation.") (evidence E12) (turn 16))
    (target (one-of donate-all donate-a-little) (words "Ok! I will make the donation.") (evidence E15) (turn 18)))
  (answer-with most-specific-chain))
