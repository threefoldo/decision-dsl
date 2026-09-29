(decision donation-13392
  (uses general-v6)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (values person helping-children) (words "I've a friend that is from a foreign country and they're in a bad situation in that place, so I think it's very important to help them in anyway we can") (evidence E5) (hypothesis "'help them' may mean people in the friend's country in general, not children; the valued goal would then be helping people abroad, which no world fact links to this option"))
    (fact (interested-in person helping-children-abroad) (words "Save the Children sounds amazing, so, please let me know, it's there anyway one can contribute or participate for the cause?") (evidence E6))
    (fact (asks-about person the-charitys-work-reports) (words "they've some webpage or some kind of way that you can see all the process that they made to help the children? I really want to know about the project in general") (evidence E8))
    (fact (asks-about person donating-here-now) (words "it's something I can donated here right now?") (evidence E15))
    (fact (takes-task-as person paying-separately-on-the-website) (words "Sorry, but right now I can't, let me organized my money and then I would go to the page") (evidence E17) (hypothesis "'let me organize my money and then go to the page' may be a polite way of declining, not a misreading of how the gift is paid"))
    (fact (moves-action-later person donate-all) (words "Sorry, but right now I can't, let me organized my money and then I would go to the page") (evidence E17) (hypothesis "the words name no amount; the deferral may cover any gift, including donate-a-little"))
    (fact (asks-for persuader donate-all) (words "Yes, you can donate the maximum amount immediately.") (evidence E16))
    (fact (moves-action-later person donate-a-little) (words "Sorry, but right now I can't, let me organized my money and then I would go to the page") (evidence E17) (hypothesis "the words name no amount; the deferral may cover any gift, including donate-a-little"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
    (target give-nothing (words "Sorry, but right now I can't") (evidence E18) (turn 22)))
  (answer-with most-specific-chain))
