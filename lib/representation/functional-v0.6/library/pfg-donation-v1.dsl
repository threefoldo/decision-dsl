;; pfg-donation-v1 · functional-v0.6 · scenario layer (from v0.5 pfg-donation-v4), extending giving-v1
;; Universal within one scenario: the PersuasionForGood task, where a persuadee may give part of a $2 task payment to
;; Save the Children. It is shared by every person in the scenario, and holds for no other.
(library pfg-donation-v1
  (extends giving-v1)
  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))
  (fact (part-of small-part task-pay) (source "scenario: a small gift is a part of the task payment"))
  (fact (small small-part) (source "scenario: that part is small"))
  (fact (part-of task-pay money) (source "scenario: the task payment becomes part of the person's money")))
