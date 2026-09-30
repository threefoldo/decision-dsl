;; giving-v4 · domain layer (functional-v0.4); as giving-v2, extending general-v11 · 2026-09-29
;; Universal within the domain of giving: not about one person or one time, and not true of every domain.
(library giving-v4
  (extends general-v11)
  (fact (kind-of helping-children-abroad helping-children) (source "domain: children abroad are children"))
  (fact (kind-of helping-children-abroad charity) (source "domain: a children's charity is a charity"))
  (fact (kind-of helping-children charity) (source "domain: helping children is charitable giving")))
