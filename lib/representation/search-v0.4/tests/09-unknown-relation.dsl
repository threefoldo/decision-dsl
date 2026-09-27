; Review probe unknown-relation: v0.2 treated an undeclared relation as same-meaning.
; expect-status: rejected
; expect-reason: relation nonsense is not declared
(decision rating
  (uses everyday-v4)
  (options on-scale (1 low) (2 middle) (3 high))
  (thing prior (rating 3))
  (thing target (relation nonsense) (partner prior))
  (try use-the-related-statement)
  (answer-with (first-rule-that-answers))
  (predict (each item in target)))
