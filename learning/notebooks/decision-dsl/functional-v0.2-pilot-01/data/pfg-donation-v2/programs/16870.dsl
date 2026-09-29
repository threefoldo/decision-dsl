(decision donation-16870
  (uses pfg-donation-v2)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (contributes-regularly person helping-children) (words "I DONATE SO MANY CHARITIES FOR THE CHILDREN.") (evidence E3))
    (fact (has-given-to person helping-children-abroad) (words "OH, I DONATE A MONEY FOR THEM.") (evidence E5))
    (fact (asks-for-some persuader helping-children-abroad) (words "It would be great if you could donate today. It would help out displaced children facing troubles in Syria.") (evidence E6))
    (fact (moved-by-need person helping-children-abroad) (words "OH, I AM SO SAD ABOUT THAT NEWS.") (evidence E7))
    (fact (small-is-enough persuader helping-children-abroad) (words "Even 1 cent goes a long way to help providing help for children in need. One cent can buy a pound of grain which could last for weeks for a small family.") (evidence E8))
    (fact (values person helping-children) (words "I AM VERY HAPPY TO DONATE TO THE CHILDREN.") (evidence E11)))
  (targets
    (target donate-a-little (words "OK, I GIVE 10 CENT TO THEM.") (evidence E9) (turn 12)))
  (statements
    (approval (approves person helping-children-abroad) (words "OK ITS VERY NICE OF DOING. I AM HAPPY FOR U.") (evidence E13))
    (approval (approves person helping-children-abroad) (words "OK, KEEP DONATING TO THE CHILDREN.") (evidence E14)))
  (answer-with most-specific-chain))
