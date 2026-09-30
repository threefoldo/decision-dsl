;; giving-v6 · domain layer (functional-v0.7); as giving-v2, extending general-v13 · 2026-09-29
;; Universal within the domain of giving: not about one person or one time, and not true of every domain.
(library giving-v6
  (extends general-v13)
  (fact (kind-of helping-children-abroad helping-children) (source "domain: children abroad are children"))
  (fact (kind-of helping-children-abroad charity) (source "domain: a children's charity is a charity"))
  (fact (kind-of helping-children charity) (source "domain: helping children is charitable giving")))
