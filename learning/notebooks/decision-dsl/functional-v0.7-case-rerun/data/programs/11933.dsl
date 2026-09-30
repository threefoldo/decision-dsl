(decision donation-11933
  (uses pfg-donation-v6)
  (events
    (event (asks-about person helping-children-abroad) (words "I might have, can you give me a little more information about their purpose?") (evidence E6) (turn 8))
    (event (asks-for-some persuader helping-children-abroad) (words "So let's remember that we are not here just to be sad about it but to be part of the solution.") (evidence E15) (turn 17))
    (event (asks-for-some persuader helping-children-abroad) (words "How much would you like to donate?") (evidence E18) (turn 19)))
  (states
    (state (moved-by-need person helping-children) (words "it so sad to hear about kids who can't get basic nutrition") (evidence E14) (turn 16)))
  (preferences
    (preference (values person charity) (words "I also like to make donations to causes that are important to me.") (evidence E3) (turn 4) (hypothesis "a liking for giving to causes important to them, which need not include this one"))
    (preference (values person helping-children) (words "that is a great cause and i love to help out charities that promote children's rights") (evidence E8) (turn 10))
    (preference (interested-in person helping-children-abroad) (words "I know I would") (evidence E10) (turn 12))
    (preference (interested-in person helping-children-abroad) (words "I want to be part of the answer.") (evidence E17) (turn 18))
    (preference (interested-in person helping-children-abroad) (words "Yup, that's why I am so willing do make a donation.") (evidence E16) (turn 18) (because (moved-by-need person helping-children))))
  (habits
    (habit (contributes-regularly person helping-children) (words "I donate regularly to the make-a-wish foundation") (evidence E4) (turn 6) (hypothesis "describes giving to Make-A-Wish elsewhere and may have no bearing on this request")))
  (statements
    (choice (one-of donate-all donate-a-little) (words "I'm going to keep the amount I'm going to donate to myself.") (evidence E19) (turn 20))
    (reason (for E19) (says "feels awkward discussing the amount with a stranger (a reason for withholding the amount, not for the gift)") (words "I feel awkward discussing that with a stranger.") (evidence E20) (turn 20))
    (judgment (approves person helping-children-abroad) (words "that is a great cause and i love to help out charities that promote children's rights") (evidence E8) (turn 10))
    (judgment (approves person helping-children-abroad) (words "i agree, its very important that 100% of my donation goes towards the cause") (evidence E12) (turn 14))
    (claim (says "Save the Children promotes children's rights, provides relief and supports children in developing countries") (by persuader) (words "Save the Children is an international non-governmental organization that promotes children's rights, provides relief and helps support children in developing countries.") (evidence E7) (turn 9))
    (claim (says "every donation goes to a trustable fund") (by persuader) (words "This organization is just so wonderful that every donation will be going to a trustable fund.") (evidence E11) (turn 13))
    (claim (says "knew children who died from hunger; this organization tries to prevent that") (by persuader) (words "I knew a couple of kids that died from hunger but this organization will try to decrease this horrible situations from happening.") (evidence E13) (turn 15))))
