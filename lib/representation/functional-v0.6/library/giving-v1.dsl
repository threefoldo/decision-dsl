;; giving-v1 · functional-v0.6 · domain layer (from v0.5 giving-v4), extending rules-v1
;; Universal within the domain of giving: not about one person or one time, and not true of every domain.
(library giving-v1
  (extends rules-v1)
  (fact (kind-of helping-children-abroad helping-children) (source "domain: children abroad are children"))
  (fact (kind-of helping-children-abroad charity) (source "domain: a children's charity is a charity"))
  (fact (kind-of helping-children charity) (source "domain: helping children is charitable giving")))
