(decision donation-11791
  (uses pfg-donation-v1)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (interested-in person helping-children-abroad) (words "I have been reading articles about Save the Children charity and I find them quite interesting.") (evidence E2))
    (fact (believes-effective person donate-a-little) (words "I have read that 86% of the funds raised go directly to benefiting the children.") (evidence E3))
    (fact (has-given-to person charity) (words "I use Charity Navigator when I decide to make donations.") (evidence E17))
    (fact (believes-effective person donate-all) (words "I feel confident that the money would be well spent.") (evidence E21))
    (fact (asks-for-some persuader helping-children-abroad) (words "How much do you like to donate to the charity now? Your donation will be directly deducted from your task payment. You can choose any amount from $0 to all your payment.") (evidence E19)))
  (targets
    (target (one-of donate-all donate-a-little) (words "I will be making a donation to Save the Children organization.") (evidence E18) (turn 16))
    (target donate-all (words "I would absolutely donate the whole amount from this survey.") (evidence E20) (turn 18)))
  (statements
    (approval (approves person helping-children-abroad) (words "I think that this organization is a very good organization and have competent people running it.") (evidence E10)))
  (answer-with most-specific-chain))
