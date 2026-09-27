; Test library: a rule that computes a rating outside the scale.
(library off-scale
  (relation opposite-of (source "test"))
  (rule add-ten
    (says "Rate ten above the related statement.")
    (source "test")
    (needs (the partner of item))
    (answer (plus (the rating of (the partner of item)) 10))))
