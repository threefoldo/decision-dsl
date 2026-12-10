(decision donation-14373
  (uses general-v7)
  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (facts
    (fact (contributes-regularly person helping-children) (words "Thats great, I do too, well not a lot but what I can give.") (evidence E3) (hypothesis "'I do too, well not a lot' may mean she gives to children's causes now and then, not regularly: (has-given-to person helping-children)"))
    (fact (has-given-to person charity) (words "I also like to give to Goodwill, they aren't a specific childrens charity but they do help kids as well.") (evidence E9))
    (fact (believes-effective person donate-all) (words "Oh yes I have heard of that, it is very good and reputable from what I hear!") (evidence E8) (hypothesis "'very good and reputable from what I hear' may be approval of the charity's name only, not a belief that a gift from the payment achieves its goal"))
    (fact (believes-effective person donate-a-little) (words "Oh yes I have heard of that, it is very good and reputable from what I hear!") (evidence E8) (hypothesis "as for donate-all: approval of the charity's reputation, not a belief about this gift"))
    (fact (interested-in person helping-children) (words "I would like to help the children in Africa too, they have basic needs that a couple dollars could really help!") (evidence E10))
    (fact (moves-action-later person donate-all) (words "I think I will look into save the children later, thanks for the advice") (evidence E11) (hypothesis "'look into save the children later' may be a polite close or a plan to read about the charity, not a move of the gift out of the task"))
    (fact (moves-action-later person donate-a-little) (words "I think I will look into save the children later, thanks for the advice") (evidence E11) (hypothesis "as for donate-all: a polite close, not a deferral of any gift"))
    (fact (part-of small-part task-pay) (evidence world))
    (fact (small small-part) (evidence world))
    (fact (kind-of helping-children-abroad helping-children) (evidence world))
    (fact (kind-of helping-children-abroad charity) (evidence world))
    (fact (part-of task-pay money) (evidence world)))
  (targets
)
  (answer-with most-specific-chain))
