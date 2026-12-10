(decision donation-17613
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (contributes-regularly person charity) (words "Is this monthly donations because I already donate to an organization") (evidence E13))
    (fact (asks-about person donation-frequency) (words "Is this monthly donations because I already donate to an organization") (evidence E13))
    (fact (asks-for persuader donate-a-little) (words "This is a one time very small donation.  50 cents from your earnings that you will be paid from this task!") (evidence E14))
    (fact (considers person donate-a-little) (words "Hmmm what about 20 cents.") (evidence E15) (hypothesis "'what about 20 cents' may be a committed counter-offer rather than a question, which would make it a statement of the choice (donate-a-little)"))
    (fact (doubts-effect person donate-all) (words "Yes if the money donated really goes to the children then it would be perfect.") (evidence E5) (hypothesis "a passing remark she set aside by the time of the ask, not a condition still standing"))
    (fact (doubts-effect person donate-a-little) (words "Yes if the money donated really goes to the children then it would be perfect.") (evidence E5) (hypothesis "as for donate-all: a passing remark, not a standing condition"))
    (fact (has-given-to person helping-children) (words "Yes I have and my father sponsored one from 2 until she was 18") (evidence E7))
    (fact (small-is-enough person helping-children) (words "I think that is awesome") (evidence E11) (hypothesis "'I think that is awesome' may approve the idea that many small gifts add up without her believing her own small gift is enough: (approves person everyone-gives-a-little)"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
