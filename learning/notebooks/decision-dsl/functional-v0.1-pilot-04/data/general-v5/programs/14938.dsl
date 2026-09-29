(decision donation-14938
  (uses general-v5)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (asks-about person what-save-the-children-does) (words "Do you know what Save the Children does as a charity?") (evidence E4))
    (fact (asks-for persuader donate-all) (words "We're agreeing to donate the full amount, right?") (evidence E17))
    (fact (values person helping-children) (words "I'd rather kids in need get the money.") (evidence E9))
    (fact (worries-too-little person donate-all) (words "Oh man, now I wish I could donate more.") (evidence E13) (hypothesis "'I wish I could donate more' is a wish to exceed the cap, not a worry that $2 is not enough; E14 says it will go a long way"))
    (fact (believes-effective person donate-all) (words "But I bet this 2 dollars will go a long way to helping those kids.") (evidence E14))
    (fact (moved-by-need person helping-children) (words "It's horrifying to think about what those kids have been through.") (evidence E15))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world)))
  (targets
    (target (one-of donate-all donate-a-little) (words "Absolutely!") (evidence E3) (turn 4))
    (target donate-all (words "Yeah, let's go for it.") (evidence E8) (turn 8))
    (target donate-all (words "And yes, let's donate the full amount.") (evidence E18) (turn 20)))
  (answer-with most-specific-chain))
