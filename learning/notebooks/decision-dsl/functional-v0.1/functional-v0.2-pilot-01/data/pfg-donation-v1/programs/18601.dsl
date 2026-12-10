(decision donation-18601
  (uses pfg-donation-v1)
  (asks "all of the task payment, a small part, or nothing?")
  (facts
    (fact (contributes-regularly person helping-children) (words "I do. We donate to St Jude's regularly and do a fundraiser for the CF Foundation every year.") (evidence E9))
    (fact (contributes-regularly person charity) (words "I do. We donate to St Jude's regularly and do a fundraiser for the CF Foundation every year.") (evidence E9))
    (fact (same-situation persuader person) (words "After I had my baby, I started becoming interested in the charity, Save the Children.") (evidence E6))
    (fact (asks-for-some persuader helping-children-abroad) (words "If you ever have any extra to spare, you should consider donating to Save the Children too.  When I read about what they do, I just feel so blessed to have my baby safe with me.") (evidence E10))
    (fact (moved-by-need person helping-children-abroad) (words "We do often take things like that for granted.") (evidence E11) (hypothesis "Polite agreement with the persuader's remark about feeling blessed, doing no work in the choice, is about as plausible."))
    (fact (asks-about person share-reaching-the-charity) (words "Do you know how much of donations go directly to the charity. Some foundations do a better job then others.") (evidence E12))
    (fact (asks-about person what-the-charity-does) (words "What kinds of things do they do for children? Is it nutrition related? Or education?") (evidence E8))
    (fact (asks-about person how-to-donate) (words "How do I do it? Do I just say the amount?") (evidence E17)))
  (targets
    (target (one-of donate-all donate-a-little) (words "Sounds like they a good job.  I would like to make a donation.") (evidence E14) (turn 14)))
  (statements
    (approval (approves person helping-children-abroad) (words "Sounds like they a good job.  I would like to make a donation.") (evidence E14)))
  (answer-with most-specific-chain))
